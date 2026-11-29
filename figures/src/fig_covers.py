"""Clean, label-free renders used as GitBook card covers."""
import sys
sys.path.insert(0, '.')
from yxr import *
import parts as P, scene as S
import fig_print as FP

G = S.asm_groups()
CAM = Camera(az=-50, el=27)
MECH = [k for k in G if not k.startswith('wire')]


def out(name, I, cam, scale=0.25, caps=None):
    f = Figure(name, I, cam, scale=scale, margin=0.6)
    if caps:
        f.caps = caps
    f.render()
    f.write_tex(standalone_border='2pt')


def cover_printing():
    lay = [(FP.on_bed(P.lower_part(), (-42, 14)), 'housing'), (FP.on_bed(P.upper_part(), (16, 14), Tx(180)), 'housing'),
           (FP.on_bed(P.spacer1(), (54, 14)), 'spacer'), (FP.on_bed(P.spacer2(), (50, -22)), 'spacer'),
           (FP.on_bed(P.spacer2(), (60, -22)), 'spacer'), (FP.on_bed(P.driving_gear_local(), (-44, -30)), 'gear24')]
    g, s_ = P._driven_split(); full = merge([g, s_]); lo, hi = full.bbox(); c = (lo + hi) / 2
    off = np.array([-6 - c[0], -30 - c[1], -lo[2]])
    I = [FP.bed(-75, -50, 75, 42)] + [Inst(m, PAL[k]) for m, k in lay]
    I += [Inst(g.moved(off), PAL['gear12']), Inst(s_.moved(off), '#B8BEC6')]
    out('cover_printing', I, FP.CAM, 0.12)


def cover_assembly():
    I = S.insts(G, ['lower', 'pcb'] + ['pcb_screw%d' % i for i in range(4)] + ['brg_axle_low', 'gear24', 'gear24_nut'])
    I += S.insts(G, ['gear12', 'magnet', 'brg_magnet_gear'], offset=(0, 0, 14))
    I += S.insts(G, ['brg_axle_up'], offset=(0, 0, 12))
    out('cover_assembly', I, CAM, 0.25)


def cover_mechanical():
    base = [k for k in MECH if not k.startswith('h_screw') and k != 'upper']
    I = S.insts(G, base) + S.insts(G, ['upper'], offset=(0, 0, 16)) + S.insts(G, ['h_screw%d' % i for i in range(4)], offset=(0, 0, 32))
    out('cover_mechanical', I, CAM, 0.25)


def cover_electronics():
    flip = Ty(180)
    meshes = [(m.transform(flip), ck) for m, ck in P.as5600_board(z_top=0.0)]
    zb = -1.6
    for i, ((x, y, nm), col) in enumerate(zip(P.PADS_SIG, ('red', 'yellow', 'black'))):
        dy = (i - 1) * 1.6
        ctrl = [(x, y, zb - 0.05), (x, y, zb - 0.9), (x * 0.62, y * 0.55, zb - 1.8), (-1.0, dy * 0.9, zb - 3.2),
                (-1.0, dy, zb - 7), (2.0, dy - 4, zb - 11), (9.0, dy - 12, zb - 12)]
        meshes.append((tube(smooth_path(ctrl, 120), 0.55, 12).transform(flip), col))
    xg, yg = P.PADS_SIG[2][0], P.PADS_SIG[2][1]; xd, yd = P.PAD_DIR[0], P.PAD_DIR[1]
    jctrl = [(xg, yg, zb - 0.05), (xg * 0.91, yg * 0.9, zb - 0.6), (xg * 0.41, yg + (yd - yg) * 0.22, zb - 0.7),
             (xd * 0.41, yd - (yd - yg) * 0.22, zb - 0.7), (xd * 0.91, yd * 0.93, zb - 0.6), (xd, yd, zb - 0.05)]
    meshes.append((tube(smooth_path(jctrl, 60), 0.35, 10).transform(flip), 'black'))
    out('cover_electronics', [Inst(m, PAL[k]) for m, k in meshes], Camera(az=-50, el=34), 0.40)


def cover_applications():
    T = Tt(-15.406, 6.542, 0) @ Tz(45)
    I = [Inst(m.transform(T), PAL.get(ck, ck)) for k in MECH for m, ck in G[k]]
    I.append(Inst(load_stl(P.REPO + 'pod v2 body.stl'), '#D8CDBE'))
    t = np.linspace(0, 2 * np.pi * 78, 78 * 14); x = -85.0 + (t / t[-1]) * 50.5
    I.append(Inst(tube(np.c_[x, 6.35 + 2.2 * np.cos(t), 12.6 + 2.2 * np.sin(t)], 0.32, 6), '#9AA3AD', lw_scale=0.6, feature_deg=60))
    out('cover_applications', I, Camera(az=-62, el=32), 0.15)


def cover_hero():
    I = S.insts(G, MECH)
    hz = P.harness(conn_pos=(-30, -30, -20), conn_dir=(-0.62, -0.78, -0.05), via=[(-6, -8, -19.0), (-16, -18, -20.0)])
    I += [Inst(m, PAL[ck]) for m, ck in hz]
    out('cover_hero', I, Camera(az=-122, el=24), 0.25)


if __name__ == '__main__':
    for fn in [cover_printing, cover_assembly, cover_mechanical, cover_electronics, cover_applications, cover_hero]:
        fn(); print('done', fn.__name__)
