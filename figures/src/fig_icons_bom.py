"""Component icons (purchased + printed parts) and the BOM plate."""
import sys, math
sys.path.insert(0, '.')
from yxr import *
import parts as P, scene as S
from ann import *

CAM = Camera(az=-52, el=27)
SC = 0.20          # cm per mm (true relative scale for the BOM plate)


def inst_list(meshlist, offset=(0, 0, 0), T=None):
    out = []
    for m, ck in meshlist:
        mm = m.transform(T) if T is not None else m
        out.append(Inst(mm.moved(offset), PAL.get(ck, ck)))
    return out


def stripped_wire(path, col):
    """wire with insulation + 3 mm of bare copper at the far end"""
    p = np.asarray(path, float)
    seg = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)])
    cut = seg[-1] - 3.0
    k = np.searchsorted(seg, cut)
    ins = tube(p[:k + 1], 0.6, 12)
    cu = tube(p[k:], 0.28, 8)
    return [(ins, col), (cu, 'pad')]


def wires_icon():
    out = []
    for i, col in enumerate(('red', 'yellow', 'black')):
        ctrl = [(0, i * 1.8, 0), (12, i * 1.8 + 2, 0), (24, i * 1.8 - 2, 0), (36, i * 1.8, 0)]
        out += stripped_wire(smooth_path(ctrl, 60), col)
    return out


def heatshrink_icon():
    out = []
    for i, (L, r) in enumerate([(14, 1.6), (10, 2.4)]):
        ring = P.revolve_closed([(r - 0.25, 0), (r, 0), (r, L), (r - 0.25, L)], 40)
        out.append((ring.transform(Ty(90)).moved([0, i * 7, 0]), 'shrink'))
    return out


def xh_female_with_wires(wire_len=16):
    out = []
    for m, ck in P.xh_female_3p():
        out.append((m, ck))
    for i, (x, col) in enumerate(zip((-2.5, 0, 2.5), ('red', 'yellow', 'black'))):
        ctrl = [(x, 0, 5.0), (x, 0, 9), (x * 1.3, 0, 13), (x * 1.8, 0, 6 + wire_len)]
        out.append((tube(smooth_path(ctrl, 40), 0.6, 12), col))
    return out


def as5600_kit():
    out = P.as5600_board(z_top=0.0)
    out += group_(P.magnet(diametric=True), (17.5, -6, 0))
    return out


def group_(ml, off):
    return [(m.moved(off), ck) for m, ck in ml]


def gear24_icon():
    return [(P.driving_gear_local(), 'gear24')]


def gear12_icon():
    g = P.driven_gear()
    out = [(g, 'gear12')]
    out += group_(P.bearing(), (0, 0, 6))
    return out


ICONS = {
    'icon_square_nut': lambda: [(P.square_nut(), 'steel')],
    'icon_m3x12_bh': lambda: P.iso7380_2(12),
    'icon_m3x20_csk': lambda: P.din965(20),
    'icon_mr106zz': lambda: P.bearing(),
    'icon_magnet': lambda: P.magnet(diametric=True),
    'icon_as5600_kit': as5600_kit,
    'icon_as5600_board': lambda: P.as5600_board(z_top=0.0),
    'icon_xh_female': xh_female_with_wires,
    'icon_xh_male': lambda: P.xh_male_3p(),
    'icon_wires': wires_icon,
    'icon_heatshrink': heatshrink_icon,
    'icon_lower_part': lambda: [(P.lower_part(), 'housing')],
    'icon_upper_part': lambda: [(P.upper_part(), 'housing')],
    'icon_spacer1': lambda: [(P.spacer1(), 'spacer')],
    'icon_spacer2': lambda: [(P.spacer2(+1), 'spacer')],
    'icon_gear24': gear24_icon,
    'icon_gear12': gear12_icon,
}

if __name__ == '__main__':
    only = sys.argv[1:]
    figs = {}
    for name, fn in ICONS.items():
        if only and name not in only and 'plate' not in only:
            continue
        sc = SC if name not in ('icon_lower_part', 'icon_upper_part', 'icon_spacer1') else SC * 0.6
        f = Figure(name, inst_list(fn()), CAM, scale=sc, margin=0.6)
        f.render()
        f.write_tex(standalone_border='1pt')
        figs[name] = f
        print('icon', name, f.bounds())

    # ---------------------------------------------------------------- BOM plate
    if not only or 'plate' in only:
        layout = [  # (icon, label, qty)
            ('icon_as5600_kit', r'AS5600 breakout\\+ Ø4×2 mm diametric magnet', '1 kit'),
            ('icon_mr106zz', r'Bearing MR106ZZ\\6×10×3 mm', '3 pcs'),
            ('icon_square_nut', r'M3 square nut\\DIN 562 (low)', '9 used · buy ≈20'),
            ('icon_m3x20_csk', r'M3×20 countersunk\\DIN 965, Phillips', '4 pcs'),
            ('icon_m3x12_bh', r'M3×12 button head\\ISO 7380-2, hex', '4 pcs'),
            ('icon_xh_female', r'XH 2.5 mm 3-pin\\housing + crimp contacts', '1 set'),
            ('icon_xh_male', r'XH 3-pin header\\(controller side)', '1 pc'),
            ('icon_wires', r'Hook-up wire\\AWG 22–26, 10–30 cm', '3 colours'),
            ('icon_heatshrink', r'Heat-shrink tubing\\assorted sizes', ''),
        ]
        cols = 3
        cellw = 6.2
        rows = [layout[i:i + cols] for i in range(0, len(layout), cols)]
        bodies = []
        ytop = 0.0
        for r, row in enumerate(rows):
            hmax = max(figs[ic].bounds()[3] - figs[ic].bounds()[1] for ic, _, _ in row)
            cellh = hmax + 2.6
            for c, (ic, lab, qty) in enumerate(row):
                f = figs[ic]
                x0, y0, x1, y1 = f.bounds()
                cx = c * cellw; cbot = ytop - cellh
                dx = cx + cellw / 2 - (x0 + x1) / 2
                dy = cbot + 1.55 + (hmax - (y1 - y0)) / 2 - y0
                bodies.append(f.body(dx, dy))
                bodies.append(r'\node[font=\small, align=center, text=yxdark, anchor=south] at (%.3f,%.3f) {%s};'
                              % (cx + cellw / 2, cbot + 0.3, lab))
                if qty:
                    bodies.append(r'\node[yx tag, anchor=north east] at (%.3f,%.3f) {%s};' % (cx + cellw - 0.3, ytop - 0.3, qty))
                bodies.append(r'\draw[yx box, fill=none] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (cx + 0.1, cbot + 0.1, cx + cellw - 0.1, ytop - 0.1))
            ytop -= cellh
        cellh = 0.0
        bodies.insert(0, r'\node[yx title] at (0.1,%.3f) {Purchased parts for one YUXI encoder}; \node[yx note, anchor=west] at (0.1,%.3f) {Drawn to the same scale. Quantities are per encoder.};'
                      % (0.75, 0.2))
        write_composite('bom_plate', bodies)
        print('plate written')
