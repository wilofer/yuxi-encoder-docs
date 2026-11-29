"""05 Assembly guide figures (isometric, exploded). Parts already assembled
are drawn pale ("ghost"); parts added in the step are in full colour."""
import sys
sys.path.insert(0, '.')
from yxr import *
import parts as P, scene as S
from ann import *

G = S.asm_groups()
CAM = Camera(az=-50, el=27)


def grp(names, offset=(0, 0, 0), ghost=False):
    return S.insts(G, names, offset=offset, ghost=ghost)


def frame(f, n, title, sub, items, box_w=4.8):
    x0, y0, x1, y1 = f.bounds()
    bx = x0 - box_w - 0.4
    f.add(badge(bx + 0.45, y1 + 0.9, n, title, sub))
    f.add(partsbox(bx, y1 - 0.4, items))


def axes_list(f, pairs):
    for a, b in pairs:
        f.add(axis(f, a, b), pre=True)


# ------------------------------------------------------------------ electronics (3D)
def asm_e3_wires():
    flip = Ty(180)
    board = [(m.transform(flip), ck) for m, ck in P.as5600_board(z_top=0.0)]
    meshes = list(board)
    zb = -1.6
    tails = []
    for i, ((x, y, nm), col) in enumerate(zip(P.PADS4[:3], ('red', 'yellow', 'black'))):
        dy = (i - 1) * 1.6
        ctrl = [(x, y, zb - 0.05), (x, y, zb - 0.9), (x + 2.6, y * 0.55, zb - 1.8), (-1.0, dy * 0.9, zb - 3.2),
                (-1.0, dy, zb - 8), (-1.0, dy, zb - 22), (-1.0, dy, zb - 34)]
        path = smooth_path(ctrl, 120)
        meshes.append((tube(path, 0.55, 12).transform(flip), col))
        meshes.append((cylinder(0.95, zb - 0.55, zb, 20, cx=x, cy=y).transform(flip), 'term'))   # solder fillet
        tails.append(np.r_[path[-1]])
    xg, yg = P.PADS4[2][0], P.PADS4[2][1]; xd, yd = P.PADS4[3][0], P.PADS4[3][1]
    jctrl = [(xg, yg, zb - 0.05), (xg - 0.9, yg - 0.4, zb - 1.0), (xd - 0.9, yd + 0.4, zb - 1.0), (xd, yd, zb - 0.05)]
    meshes.append((tube(smooth_path(jctrl, 30), 0.35, 10).transform(flip), 'black'))
    meshes.append((cylinder(0.9, zb - 0.45, zb, 20, cx=xd, cy=yd).transform(flip), 'term'))
    I = [Inst(m, PAL[ck]) for m, ck in meshes]
    cam = Camera(az=-50, el=34)
    f = Figure('asm_e3_wires', I, cam, scale=0.40, margin=0.8)
    f.render()
    fx = lambda p: tuple((flip @ np.r_[p, 1])[:3])
    f.add(leader(f, fx((-6.75, 3.52, zb - 0.5)), r'solder joints as close\\to the board as possible', 3.0, 0.9))
    f.add(leader(f, fx((1.5, 0.4, zb - 2.8)), r'bend the wires towards\\the board centre', -3.4, 1.2))
    f.add(leader(f, fx((-1.0, 1.6, zb - 26)), r'3 wires of equal length\\10–30 cm', 1.4, 0.4))
    f.add(leader(f, fx((-7.6, -2.8, zb - 1.0)), r'DIR–GND jumper\\(step E2)', 2.8, -1.2))
    for (x, y, nm), col, yy in zip(P.PADS4[:3], ('yxred', 'yxyellow', 'yxblack'), (0, 1, 2)):
        pass
    f.add(r'\node[yx tag, anchor=south west] at (%.3f,%.3f) {BOTTOM SIDE UP};' % (f.bounds()[0] + 0.2, f.bounds()[1] + 0.2))
    frame(f, 'E3', 'Solder the three signal wires', 'VCC (red) · OUT (yellow) · GND (black), on the bottom side',
          [('icon_wires.pdf', '3×', 'hook-up wire, 10–30 cm')])
    f.write_tex()


# ------------------------------------------------------------------ mechanical
def asm_m1_pcb_nuts():
    cam = Camera(az=-50, el=-30)
    dz = -10
    I = grp(['lower']) + grp(['pcb_nut%d' % i for i in range(4)], (0, 0, dz))
    f = Figure('asm_m1_pcb_nuts', I, cam, scale=0.30, margin=0.8)
    f.render()
    for (x, y) in P.MOUNT:
        f.add(axis(f, (x, y, -13.4 + dz), (x, y, -12.5)), pre=True)
        f.add(arrow(f, (x, y, -13.4 + dz + 1.6), (x, y, -16.2)))
    f.add(leader(f, (8 + 2.75, -8 - 2.75, -13.4 + dz), r'push each nut fully\\into its pocket', 1.4, -0.8))
    f.add(leader(f, (-19.6, 6, -15), r'underside of the lower part\\(four square pockets)', -1.4, -1.2))
    f.add(r'\node[yx tag, anchor=south east] at (%.3f,%.3f) {VIEW FROM BELOW};' % (f.bounds()[2] - 0.2, f.bounds()[1] + 0.2))
    frame(f, 'M1', 'Square nuts for the PCB screws', 'The four nuts captured during printing are already inside.',
          [('icon_square_nut.pdf', '4×', 'M3 square nut, DIN 562'), ('icon_lower_part.pdf', '1×', 'lower part (printed)')])
    f.write_tex()


def asm_m2_pcb():
    dzp, dzs = 16, 40
    I = grp(['lower'], ghost=True)
    I += grp(['pcb'], (0, 0, dzp))
    I += grp(['pcb_screw%d' % i for i in range(4)], (0, 0, dzs))
    hz = P.harness(conn_pos=(4, -36, -21), conn_dir=(0, -1, 0), via=[(1.0, -6, -19.5)],
                   board_z_bottom=-4.6 + dzp, connector=False, loose_end=(3.0, -24, -21.5), loose_dir=(0.15, -1, -0.1))
    I += [Inst(m, PAL[ck]) for m, ck in hz]
    f = Figure('asm_m2_pcb', I, CAM, scale=0.26, margin=0.8)
    f.render()
    for (x, y) in P.MOUNT:
        f.add(axis(f, (x, y, -12.5), (x, y, -3 + dzs - 12)), pre=True)
    f.add(arrow(f, (-14.5, -14.5, dzp + 2.0), (-14.5, -14.5, dzp - 4.0)))
    f.add(arrow(f, (-8, -8, -3 + dzs - 13.0), (-8, -8, -3 + dzs - 19.0)))
    f.add(leader(f, (0, 0, dzp - 1.1), r'chip side up', -3.2, 1.8))
    f.add(leader(f, (0.0, 1.5, -10.0), r'feed the wires down through\\the window in the floor first', 3.2, -0.6))
    f.add(leader(f, (8, 8, -3 + dzs + 1.6), r'4× M3×12 into the square nuts\\(hex key 2 mm)', 1.6, 0.8))
    f.add(leader(f, (3.6, -26.4, -21.6), r'bare wire ends — the XH housing won’t\\reliably pass through the window', -0.6, -1.4, anchor='north east'))
    frame(f, 'M2', 'Mount the AS5600 board', 'Lower the board into its pocket and screw it down. No connector on the wires yet.',
          [('icon_as5600_board.pdf', '1×', 'wired AS5600 breakout'), ('icon_m3x12_bh.pdf', '4×', 'M3×12 button head')], box_w=5.2)
    f.write_tex()


BASE = ['lower', 'pcb'] + ['pcb_screw%d' % i for i in range(4)]


def asm_m3_connector():
    cam = Camera(az=-36, el=-24)
    I = grp(BASE, ghost=True)
    cp, gap = (4, -38, -21), 12.0       # pins run along global z, housing thickness along x
    hz = P.harness(conn_pos=cp, conn_dir=(0, -1, 0), via=[(1.0, -6, -19.5)], gap=gap)
    I += [Inst(m, PAL[ck]) for m, ck in hz]
    f = Figure('asm_m3_connector', I, cam, scale=0.31, margin=0.8)
    f.render()
    for z in (-2.5, 0.0, 2.5):
        f.add(arrow(f, (4, -37.6, -21 + z), (4, -43.2, -21 + z), style='yx thin arrow'))
    f.add(leader(f, (4.6, -34.5, -23.5), r'crimp a contact on each wire end\\(or use pre-crimped XH leads)', 0.2, -1.6, anchor='north west'))
    f.add(leader(f, (6.4, -47.0, -25.9), r'push the contacts in until they click:\\pin 1 \textbf{\color{yxred}VCC} · pin 2 \textbf{\color{yxyellow}OUT} · pin 3 \textbf{GND}', -0.3, -1.3, anchor='north'))
    f.add(leader(f, (0.0, -2.9, -15), r'wires come out through\\the window in the floor', 1.6, 1.2))
    f.add(r'\node[yx tag, anchor=south east] at (%.3f,%.3f) {VIEW FROM BELOW};' % (f.bounds()[2] - 0.2, f.bounds()[1] + 0.2))
    x0, y0, x1, y1 = f.bounds()
    frame(f, 'M3', 'Fit the XH connector', 'The housing won’t reliably pass the floor window, so it goes on after the board is screwed in.',
          [('icon_xh_female.pdf', '1×', 'XH 3-pin housing + 3 contacts'), ('icon_heatshrink.pdf', '', 'heat-shrink (slide on first)')], box_w=6.4)
    f.add(check(x0 - 6.8, y1 - 4.0, r'Multimeter: each pad beeps to its pin (VCC 1 · OUT 2 · GND 3); VCC–GND and OUT–GND do not.', width=6.0))
    f.write_tex()


def asm_m4_axle():
    I = grp(BASE, ghost=True)
    I += grp(['brg_axle_low'], (0, 0, 13))
    I += grp(['gear24', 'gear24_nut'], (0, 0, 24))
    f = Figure('asm_m4_axle', I, CAM, scale=0.28, margin=0.8)
    f.render()
    f.add(axis(f, (18, 0, -3), (18, 0, 33)), pre=True)
    f.add(arrow(f, (18, 0, 9.0), (18, 0, 1.0)))
    f.add(arrow(f, (18, 0, 23.0), (18, 0, 14.5)))
    f.add(leader(f, (23, 0, 13 - 1.5), r'bearing into the round seat', 1.6, -0.2))
    f.add(leader(f, (30.5, -5, 24 + 3), r'24 T gear onto the bearing', 1.2, 0.8))
    frame(f, 'M4', 'Lower axle bearing and 24 T gear', 'Gear bore and bearing line up with the wheel-axle axis.',
          [('icon_mr106zz.pdf', '1×', 'bearing MR106ZZ'), ('icon_gear24.pdf', '1×', '24 T gear (nut inside)')])
    f.write_tex()


BASE2 = BASE + ['brg_axle_low', 'gear24', 'gear24_nut']


def asm_m5_gear12():
    I = grp(BASE2, ghost=True)
    I += grp(['gear12', 'magnet', 'brg_magnet_gear'], (0, 0, 16))
    I += grp(['brg_axle_up'], (0, 0, 14))
    f = Figure('asm_m5_gear12', I, CAM, scale=0.28, margin=0.8)
    f.render()
    f.add(axis(f, (0, 0, -1), (0, 0, 30)), pre=True)
    f.add(axis(f, (18, 0, 6), (18, 0, 26)), pre=True)
    f.add(arrow(f, (0, 0, 15.0), (0, 0, 2.5)))
    f.add(arrow(f, (18, 0, 19.0), (18, 0, 9.5)))
    f.add(leader(f, (-6.8, -2, 16 + 3), r'12 T magnet gear over the chip,\\teeth meshed with the 24 T gear', -1.0, -2.6))
    f.add(leader(f, (23, 0, 14 + 7.5), r'upper axle bearing', 1.4, 0.8))
    frame(f, 'M5', 'Magnet gear and upper axle bearing', 'Magnet face points down to the AS5600.',
          [('icon_gear12.pdf', '1×', '12 T gear (magnet + bearing inside)'), ('icon_mr106zz.pdf', '1×', 'bearing MR106ZZ')])
    f.write_tex()


BASE3 = BASE2 + ['gear12', 'magnet', 'brg_magnet_gear', 'brg_axle_up']


def asm_m6_spacers():
    I = grp(BASE3, ghost=True)
    I += grp(['spacer1', 'spacer2a', 'spacer2b'], (0, 0, 9))
    f = Figure('asm_m6_spacers', I, CAM, scale=0.28, margin=0.8)
    f.render()
    for (x, y) in P.HOUSING_SCREWS:
        f.add(axis(f, (x, y, 0 if x > 0 else 6), (x, y, 17)), pre=True)
    f.add(leader(f, (-11.6, 12, 6.8 + 9), r'spacer 1 on the left flange', 1.0, 1.4))
    f.add(leader(f, (6.6 + 3, -15.32, 0.8 + 9), r'spacer 2 on both right-hand\\screw holes (×2)', 1.6, -0.6))
    f.add(arrow(f, (-15.6, 0, 6 + 9 - 0.5), (-15.6, 0, 7.4)))
    for yy in (-15.32, 15.32):
        f.add(arrow(f, (6.6, yy, 9 - 0.5), (6.6, yy, 1.4), style='yx thin arrow'))
    frame(f, 'M6', 'Place the spacers', 'They set the 0.8 mm gap between the two housing halves.',
          [('icon_spacer1.pdf', '1×', 'spacer 1'), ('icon_spacer2.pdf', '2×', 'spacer 2')])
    f.write_tex()


BASE4 = BASE3 + ['spacer1', 'spacer2a', 'spacer2b']


def asm_m7_upper():
    I = grp(BASE4, ghost=True)
    I += grp(['upper'], (0, 0, 16))
    I += grp(['h_screw%d' % i for i in range(4)], (0, 0, 34))
    f = Figure('asm_m7_upper', I, CAM, scale=0.26, margin=0.8)
    f.render()
    for (x, y) in P.HOUSING_SCREWS:
        f.add(axis(f, (x, y, -6), (x, y, 34 + 9.8 - 20)), pre=True)
    f.add(axis(f, (0, 0, 9), (0, 0, 16 + 9.8)), pre=True)
    f.add(axis(f, (18, 0, 9), (18, 0, 16 + 9.8)), pre=True)
    f.add(arrow(f, (-22.5, 0, 16 + 4), (-22.5, 0, 12)))
    f.add(arrow(f, (-15.6, -15.32, 34 + 9.8 + 6.5), (-15.6, -15.32, 34 + 9.8 + 1.0)))
    f.add(leader(f, (25.0, 0, 16 + 8), r'both bearings slide into\\the Ø10 bores', 1.4, 0.6))
    f.add(leader(f, (6.6, 15.32, 34 + 9.8), r'4× M3×20 countersunk —\\tighten evenly, crosswise', 1.6, 0.6))
    frame(f, 'M7', 'Close the housing', 'Screws go into the nuts captured in the lower part.',
          [('icon_upper_part.pdf', '1×', 'upper part (printed)'), ('icon_m3x20_csk.pdf', '4×', 'M3×20 countersunk')])
    f.write_tex()


def asm_m8_done():
    names = [k for k in G if not k.startswith('wire')]
    I = grp(names)
    hz = P.harness(conn_pos=(4, -36, -21), conn_dir=(0, -1, 0), via=[(1.0, -6, -19.5), (2.5, -16, -21)])
    I += [Inst(m, PAL[ck]) for m, ck in hz]
    f = Figure('asm_m8_done', I, CAM, scale=0.28, margin=0.8)
    f.render()
    a0 = f.P(18, 0, 7.5)
    f.add(r'\draw[yx thin arrow, draw=yxblue, line width=1.2pt] (%.3f,%.3f) ++(-1.6,0.35) arc[start angle=160, end angle=20, x radius=1.7, y radius=0.6];' % a0)
    f.add(leader(f, (31, 0, 3), r'turn by hand: smooth,\\no binding', 1.2, 0.8))
    x0, y0, x1, y1 = f.bounds()
    f.add(check(x0 - 5.2, y1 - 0.4, r'The magnet gear turns twice for every turn of the 24-tooth gear. Connect the XH plug to the controller.', width=4.6))
    f.add(badge(x0 - 4.75, y1 + 0.9, 'M8', 'Finished encoder', 'Ready to mount on the 6 mm wheel axle.'))
    f.write_tex()


if __name__ == '__main__':
    which = sys.argv[1:] or ['asm_e3_wires', 'asm_m1_pcb_nuts', 'asm_m2_pcb', 'asm_m3_connector', 'asm_m4_axle', 'asm_m5_gear12',
                             'asm_m6_spacers', 'asm_m7_upper', 'asm_m8_done']
    for w in which:
        globals()[w]()
        print('done', w)
