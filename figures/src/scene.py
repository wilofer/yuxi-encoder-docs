"""Assembly-level helpers: every part group in its assembled position, plus
ghosting / exploding utilities used by the step figures."""
import numpy as np
from yxr import *
import parts as P


def group(meshlist, offset=(0, 0, 0), T=None):
    out = []
    for m, ck in meshlist:
        mm = m.transform(T) if T is not None else m
        out.append((mm.moved(offset), ck))
    return out


def asm_groups(wire_exit=14.0):
    G = {}
    G['lower'] = [(P.lower_part(), 'housing')]
    G['upper'] = [(P.upper_part(), 'housing')]
    G['spacer1'] = [(P.spacer1(), 'spacer')]
    G['spacer2a'] = [(P.spacer2(+1), 'spacer')]
    G['spacer2b'] = [(P.spacer2(-1), 'spacer')]
    G['gear24'] = [(P.driving_gear(), 'gear24')]
    G['gear24_nut'] = [(P.nut_in_driving_gear(), 'steel')]
    G['gear12'] = [(P.driven_gear(), 'gear12')]
    G['magnet'] = group(P.magnet(), (0, 0, 1.2))
    for k, pos in P.BEARING_POS.items():
        G['brg_' + k] = group(P.bearing(), pos)
    G['pcb'] = P.as5600_board(z_top=-3.0)
    for i, (x, y) in enumerate(P.MOUNT):
        G['pcb_screw%d' % i] = group(P.iso7380_2(12), (x, y, -3.0))
        G['pcb_nut%d' % i] = [(P.square_nut().moved([x, y, -12.5 - 0.9]), 'steel')]
    for i, (x, y) in enumerate(P.HOUSING_SCREWS):
        G['h_screw%d' % i] = group(P.din965(20), (x, y, 9.8))
        G['h_nut%d' % i] = [(P.square_nut().moved([x, y, -8.0 + 0.9 + 0.1]), 'steel')]
    wp = P.wire_paths(wire_exit)
    for nm, col in (('VCC', 'red'), ('OUT', 'yellow'), ('GND', 'black')):
        G['wire_' + nm] = [(tube(wp[nm], 0.55, 12), col)]
    return G


def insts(groups, names, color_over=None, ghost=False, offset=(0, 0, 0), lw=1.0, edges=True, feature_deg=32):
    out = []
    for nm in names:
        for m, ck in groups[nm]:
            c = PAL[ck] if ck in PAL else ck
            if color_over is not None:
                c = color_over if isinstance(color_over, str) else color_over.get(ck, c)
            if ghost:
                c = mix(c, '#FFFFFF', 0.62)
            out.append(Inst(m.moved(offset), c, name=nm, lw_scale=lw * (0.75 if ghost else 1.0), edges=edges,
                            edge_color='#8D97B3' if ghost else '#151C36', feature_deg=feature_deg))
    return out


ALL = None
