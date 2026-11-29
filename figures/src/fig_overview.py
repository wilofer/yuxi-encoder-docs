"""01 Overview figures: hero, exploded overview, cutaway."""
import sys
sys.path.insert(0, '.')
from yxr import *
import parts as P, scene as S
from ann import *

G = S.asm_groups()
MECH = [k for k in G if not k.startswith('wire')]


def hero():
    cam = Camera(az=-122, el=24)
    I = S.insts(G, MECH)
    hz = P.harness(conn_pos=(-30, -30, -20), conn_dir=(-0.62, -0.78, -0.05), via=[(-6, -8, -19.0), (-16, -18, -20.0)])
    I += [Inst(m, PAL[ck]) for m, ck in hz]
    f = Figure('ov_hero', I, cam, scale=0.30, margin=0.8)
    f.render()
    x0, y0, x1, y1 = f.bounds()
    f.add(leader(f, (-19.6, 13, -12), 'Printed housing\\\\(lower + upper part)', -1.6, -1.0))
    f.add(leader(f, (27.5, -6, 3), '24-tooth driving gear\\\\on the 6 mm wheel axle', 1.4, 1.2))
    f.add(leader(f, (0, 0, 9.8), 'Magnet gear (12 T) +\\\\AS5600 sensor inside', 1.8, 2.6))
    f.add(leader(f, (-15.6, -15.32, 9.8), '4× M3×20 countersunk', -1.4, 1.3))
    f.add(leader(f, (-30, -30, -17.0), 'XH 2.5 mm 3-pin\\\\VCC · OUT · GND', -1.2, -0.9))
    f.write_tex()


def exploded():
    cam = Camera(az=-52, el=20)
    off = {
        'pcb_nut': -14, 'lower': 0, 'pcb': 18, 'pcb_screw': 30, 'brg_axle_low': 34, 'gear24': 46, 'gear24_nut': 46,
        'gear12': 60, 'magnet': 60, 'brg_magnet_gear': 60, 'brg_axle_up': 64, 'spacer': 74, 'upper': 84, 'h_screw': 102,
    }
    I = []
    for k in MECH:
        if k.startswith('h_nut'):
            continue
        key = max((p for p in off if k.startswith(p)), key=len, default=None)
        dz = off.get(key, 0)
        I += S.insts(G, [k], offset=(0, 0, dz))
    f = Figure('ov_exploded', I, cam, scale=0.17, margin=1.0)
    f.render()
    x0, y0, x1, y1 = f.bounds()
    # axes
    for (x, y) in P.MOUNT:
        f.add(axis(f, (x, y, -14 - 12.5), (x, y, 30 - 3)), pre=True)
    for (x, y) in P.HOUSING_SCREWS:
        f.add(axis(f, (x, y, -8), (x, y, 102 - 20)), pre=True)
    f.add(axis(f, (18, 0, -3), (18, 0, 84 + 9.8)), pre=True)
    f.add(axis(f, (0, 0, -1), (0, 0, 84 + 9.8)), pre=True)
    items = [
        ((10.5, -8, -14 - 13.4), 'M3 square nuts (PCB)'),
        ((-19.6, -12, -6), 'Lower part'),
        ((-11.6, -6, 18 - 3.8), 'AS5600 breakout'),
        ((-8, -8, 30 - 1.4), 'M3×12 button head'),
        ((23, 0, 34 - 1.5), 'Axle bearing, lower'),
        ((30, -4, 46 + 3), '24 T driving gear'),
        ((-6.5, -3, 60 + 3), '12 T magnet gear'),
        ((23, 0, 64 + 7.5), 'Axle bearing, upper'),
        ((-19.6, -10, 74 + 6.4), 'Spacers 0.8 mm'),
        ((-19.6, -10, 84 + 6), 'Upper part'),
        ((-15.6, -15.32, 102 - 1), 'M3×20 countersunk'),
    ]
    legend = []
    for i, (p3, txt) in enumerate(items, 1):
        u, v = f.P(p3)
        dx = -1.1 if u < (x0 + x1) / 2 + 0.6 else 1.1
        f.add(balloon(f, p3, i, dx, 0.25))
        legend.append(r'\textbf{%d}\enspace %s' % (i, txt))
    f.add(r'\node[yx box, anchor=north west, inner sep=3mm, font=\small, align=left] at (%.3f,%.3f) {%s};'
          % (x1 + 0.4, y1 - 0.2, r'\\[2pt]'.join(legend)))
    f.add(r'\node[yx note, anchor=north west] at (%.3f,%.3f) {\parbox{4.6cm}{\raggedright The magnet, the nut in the 24 T gear and the bearing of the 12 T gear are inserted during printing (see Printing guide).}};'
          % (x1 + 0.4, y1 - 7.6))
    f.write_tex()


def cutaway():
    cam = Camera(az=-72, el=20)
    I = S.insts(G, [k for k in MECH if not k.startswith('pcb_nut') or True])
    I2, caps = clip_insts(I, (0, 0, 0), (0, -1, 0))
    f = Figure('ov_cutaway', I2, cam, scale=0.34, margin=0.8)
    f.caps = caps
    f.render()
    f.add(leader(f, (-1.2, 0, 2.6), 'Ø4×2 mm diametric magnet', -4.4, 1.0, elbow=True))
    f.add(leader(f, (-5.8, 0, 5.2), '12 T magnet gear', -3.0, 2.8, elbow=True))
    f.add(leader(f, (-1.0, 0, -1.6), 'AS5600 (SOIC-8)', -3.6, -0.2, elbow=True))
    f.add(leader(f, (-9, 0, -3.8), 'Breakout PCB', -2.4, -0.9, elbow=True))
    f.add(leader(f, (0, 0, -13.5), 'Wire exit window', -3.2, -0.6, elbow=True))
    f.add(leader(f, (27, 0, 1.0), '24 T driving gear', 1.2, -1.0, elbow=True))
    f.add(leader(f, (18, 0.3, 5.6), 'Ø6 mm axle bore', 2.2, 2.9, elbow=True))
    f.add(leader(f, (22.2, 0, 7.6), 'MR106ZZ bearings', 1.6, 2.0, elbow=True))
    # air-gap dimension (left of chip and magnet)
    for zz in (-1.1, 1.2):
        a_ = f.P(-2.0, 0, zz); b_ = f.P(-4.6, 0, zz)
        f.add(r'\draw[yx ext] (%.3f,%.3f) -- (%.3f,%.3f);' % (a_[0], a_[1], b_[0], b_[1]))
    a_ = f.P(-4.2, 0, -1.1); b_ = f.P(-4.2, 0, 1.2)
    f.add(r'\draw[yx dim] (%.3f,%.3f) -- (%.3f,%.3f) node[midway, left=2pt, yx dimtext] {air gap 2.3 mm};' % (a_[0], a_[1], b_[0], b_[1]))
    f.write_tex()


if __name__ == '__main__':
    which = sys.argv[1:] or ['hero', 'exploded', 'cutaway']
    for w in which:
        globals()[w]()
        print('done', w)
