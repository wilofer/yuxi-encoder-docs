"""04 Printing guide figures: print plate + one figure per G-code pause."""
import sys
sys.path.insert(0, '.')
from yxr import *
import parts as P
from ann import *

CAM = Camera(az=-55, el=38)


def bed(x0, y0, x1, y1, z=0.0):
    m = prism(rrect_pts(x1 - x0, y1 - y0, 4, 6, cx=(x0 + x1) / 2, cy=(y0 + y1) / 2), (), z - 1.5, z)
    return Inst(m, PAL['bed'], edge_color='#9AA3AD', lw_scale=0.8)


def on_bed(m, xy, rot=None):
    if rot is not None:
        m = m.transform(rot)
    lo, hi = m.bbox()
    c = (lo + hi) / 2
    return m.moved([xy[0] - c[0], xy[1] - c[1], -lo[2]])


def pr_plate():
    lay = {
        'lower': (on_bed(P.lower_part(), (-42, 14)), 'housing'),
        'upper': (on_bed(P.upper_part(), (16, 14), Tx(180)), 'housing'),
        'sp1': (on_bed(P.spacer1(), (54, 14)), 'spacer'),
        'sp2a': (on_bed(P.spacer2(), (50, -22)), 'spacer'),
        'sp2b': (on_bed(P.spacer2(), (60, -22)), 'spacer'),
        'g24': (on_bed(P.driving_gear_local(), (-44, -30)), 'gear24'),
        'g12': (on_bed(P.driven_gear(), (-6, -30)), 'gear12'),
        'sup': (on_bed(P.driven_gear(with_support=True), (-6, -30)), 'steel_dark'),
    }
    # support drawn separately (grey) at the same place as the gear
    g, s_ = P._driven_split()
    full = merge([g, s_]); lo, hi = full.bbox(); c = (lo + hi) / 2
    off = np.array([-6 - c[0], -30 - c[1], -lo[2]])
    I = [bed(-75, -50, 75, 42)]
    for k in ('lower', 'upper', 'sp1', 'sp2a', 'sp2b', 'g24'):
        m, ck = lay[k]
        I.append(Inst(m, PAL[ck]))
    I.append(Inst(g.moved(off), PAL['gear12']))
    I.append(Inst(s_.moved(off), '#B8BEC6'))
    f = Figure('pr_plate', I, CAM, scale=0.115, margin=0.5)
    f.render()
    lab = [((-42, -5.3, 21), 'Lower part', 'pause 9.15 mm', -1.4, 1.6),
           ((16, -5.3, 9), 'Upper part (flipped)', 'no pause', 0.6, 2.4),
           ((54, 0, 0.8), 'Spacer 1', 'no pause', 1.4, 1.6),
           ((55, -25, 0.8), 'Spacer 2 ×2', 'no pause', 1.6, -0.6),
           ((-44, -43, 6), '24 T driving gear', 'pause 5.95 mm', -1.2, -1.4),
           ((-6, -43, 2), '12 T magnet gear + support', 'pauses 3.35 / 9.35 mm', 0.8, -1.6)]
    for p3, name, pause, dx, dy in lab:
        f.add(leader(f, p3, r'\textbf{%s}\\\footnotesize %s' % (name, pause), dx, dy))
    x0, y0, x1, y1 = f.bounds()
    f.add(r'\node[yx note, anchor=north west] at (%.3f,%.3f) {\parbox{12cm}{All parts shown in print orientation (bed-facing face down). Prusa i3 MK3S, 0.2 mm nozzle, 0.1 mm layers (first layer 0.15 mm), gyroid 35 \%%.}};' % (x0 + 0.2, y0 - 0.1))
    f.write_tex()


def pause_fig(name, part_insts, clip_z, inserts, title, sub, labels, cam=CAM, scale=0.36, arrows=()):
    I2, caps = clip_insts(part_insts, (0, 0, clip_z), (0, 0, 1))
    f = Figure(name, I2 + inserts, cam, scale=scale, margin=0.8)
    f.caps = caps
    f.render()
    x0, y0, x1, y1 = f.bounds()
    for a, b in arrows:
        f.add(axis(f, a, b))
        f.add(arrow(f, a, (b[0], b[1], (a[2] + b[2]) / 2 + (b[2] - a[2]) * 0.15)))
    for lb in labels:
        f.add(lb(f))
    f.add(r'\node[yx tag, anchor=south west] (pt) at (%.3f,%.3f) {PAUSE};' % (x0, y1 + 0.35))
    f.add(r'\node[yx title, anchor=west] at ($(pt.east)+(0.2,0)$) {%s};' % title)
    f.add(r'\node[yx note, anchor=north west] at (%.3f,%.3f) {%s};' % (x0, y1 + 0.25, sub))
    f.write_tex()


def pr_pause_lower():
    part = [Inst(P.lower_part(), PAL['housing'])]
    zc = -6.05
    nuts, arrows = [], []
    for (x, y) in P.HOUSING_SCREWS:
        nuts.append(Inst(P.square_nut().moved([x, y, zc + 6.5]), PAL['steel']))
        arrows.append(((x, y, zc + 5.4), (x, y, -7.2)))
    labels = [lambda f: leader(f, (6.6 + 2.75, 15.32 + 2.75, zc + 7.4), r'4× M3 square nut\\DIN 562', 1.4, 0.6),
              lambda f: leader(f, (19, -9, zc), r'print stopped at\\9.15 mm (layer 91)', 1.0, -1.2)]
    pause_fig('pr_pause_lower', part, zc, nuts, 'Lower part — insert 4 square nuts',
              'Pause at 9.15 mm / layer 91. Bed-facing face: the bottom with four square holes.', labels, arrows=arrows, scale=0.30, cam=Camera(az=-55, el=50))


def pr_pause_gear24():
    g = P.driving_gear_local()
    Tinv = np.linalg.inv(P.T_DRIVING)
    nut = P.nut_in_driving_gear().transform(Tinv)        # nut in the gear's own (print) frame
    lo, hi = nut.bbox(); cen = (lo + hi) / 2
    zc = 5.75
    lift = 8.0
    ins = [Inst(nut.moved([0, 0, lift]), PAL['steel'])]
    arrows = [((cen[0], cen[1], cen[2] + lift - 3.2), (cen[0], cen[1], 5.9))]
    labels = [lambda f: leader(f, (hi[0], cen[1], cen[2] + lift + 2.6), r'1× M3 square nut\\(stands on edge)', 1.6, 0.6),
              lambda f: leader(f, (11, -6, zc), r'print stopped at\\5.95 mm (layer 59)', 1.2, -1.0)]
    pause_fig('pr_pause_gear24', [Inst(g, PAL['gear24'])], zc, ins, '24 T driving gear — insert the nut',
              'Pause at 5.95 mm / layer 59. Bed-facing face: the large flat face.', labels, arrows=arrows, scale=0.42,
              cam=Camera(az=-55, el=42))


def pr_pause_gear12_magnet():
    g, s_ = P._driven_split()
    zc = 3.15
    mag = [Inst(m.moved([0, 0, 1.2 + 9]), PAL[ck]) for m, ck in P.magnet(diametric=True)]
    arrows = [((0, 0, 1.2 + 8.6), (0, 0, 3.4))]
    labels = [lambda f: leader(f, (2.0, 0, 11.6), r'Ø4×2 mm magnet\\(any orientation)', 1.6, 0.4),
              lambda f: leader(f, (9.5, -6, zc), r'printed support ring\\(remove after print)', 1.4, -0.8),
              lambda f: leader(f, (0, -2.0, zc), r'print stopped at\\3.35 mm (layer 33)', -2.4, -1.6)]
    pause_fig('pr_pause_gear12_magnet', [Inst(g, PAL['gear12']), Inst(s_, '#B8BEC6')], zc, mag,
              '12 T magnet gear — insert the magnet', 'Pause 1 of 2 at 3.35 mm / layer 33. Bed-facing face: the large flat face.',
              labels, arrows=arrows, scale=0.42, cam=Camera(az=-55, el=40))


def pr_pause_gear12_bearing():
    g, s_ = P._driven_split()
    zc = 9.15
    brg = [Inst(m.moved([0, 0, 6 + 10]), PAL[ck]) for m, ck in P.bearing()]
    arrows = [((0, 0, 19.5), (0, 0, 9.6))]
    labels = [lambda f: leader(f, (5.0, 0, 17.5), r'MR106ZZ bearing\\pushed onto the shaft', 1.6, 0.4),
              lambda f: leader(f, (8, -8, 5), r'support ring carries\\the layers above', 1.4, -1.0),
              lambda f: leader(f, (-3.0, -1.0, zc), r'print stopped at\\9.35 mm (layer 93)', -2.2, -1.2)]
    pause_fig('pr_pause_gear12_bearing', [Inst(g, PAL['gear12']), Inst(s_, '#B8BEC6')], zc, brg,
              '12 T magnet gear — fit the bearing', 'Pause 2 of 2 at 9.35 mm / layer 93. The next layers lock the bearing on the shaft.',
              labels, arrows=arrows, scale=0.40, cam=Camera(az=-55, el=36))


if __name__ == '__main__':
    which = sys.argv[1:] or ['pr_plate', 'pr_pause_lower', 'pr_pause_gear24', 'pr_pause_gear12_magnet', 'pr_pause_gear12_bearing']
    for w in which:
        globals()[w]()
        print('done', w)
