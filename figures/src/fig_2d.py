"""2D (pure TikZ) figures: AS5600 section, electronics steps, signal chain,
applications. Geometry of the breakout comes from parts.py (STEP data)."""
import sys, math
sys.path.insert(0, '.')
from yxr import TEMPLATE, TEX_DIR, write_composite
import parts as P

S2 = 0.42   # cm per mm for board drawings


def c(x, y, s=S2):
    return '(%.3f,%.3f)' % (x * s, y * s)


def board2d(view='top', s=S2, labels=True, comps=True, label_color='white', highlight=(), dim=False, pad_names=True):
    """returns TikZ code of the breakout seen from top or bottom (bottom = mirrored in x)."""
    mx = -1 if view == 'bottom' else 1
    L = []
    # outline
    w, h, r = 23.2, 22.65, 2.0
    L.append(r'\filldraw[fill=yxpcb, draw=yxdark, line width=0.8pt, rounded corners=%.3fcm] %s rectangle %s;' % (r * s, c(-w / 2, -h / 2, s), c(w / 2, h / 2, s)))
    for (x, y) in P.MOUNT:
        L.append(r'\filldraw[fill=white, draw=yxdark, line width=0.6pt] %s circle (%.3f);' % (c(mx * x, y, s), 3.55 / 2 * s))
    for (x, y, nm) in P.PADS:
        hl = nm in highlight
        L.append(r'\filldraw[fill=%s, draw=yxdark!80, line width=0.4pt] %s circle (%.3f);' % ('yxaccent' if hl else 'yxpad', c(mx * x, y, s), 0.78 * s))
        L.append(r'\filldraw[fill=white, draw=yxdark!60, line width=0.3pt] %s circle (%.3f);' % (c(mx * x, y, s), 0.45 * s))
        if labels and pad_names:
            side = -1 if mx * x < 0 else 1
            L.append(r'\node[font=\scriptsize\bfseries, text=%s, anchor=%s] at %s {%s};'
                     % (label_color, 'west' if side < 0 else 'east', c(mx * x - side * 1.05, y, s), nm))
    if comps and view == 'top':
        # chip + leads
        for sx in (-1, 1):
            for y in (-1.905, -0.635, 0.635, 1.905):
                L.append(r'\fill[yxterm] %s rectangle %s;' % (c(sx * 1.9, y - 0.2, s), c(sx * 3.1, y + 0.2, s)))
        L.append(r'\filldraw[fill=yxchip, draw=black, line width=0.5pt] %s rectangle %s;' % (c(-1.95, -2.45, s), c(1.95, 2.45, s)))
        L.append(r'\fill[white!70!yxchip] %s circle (%.3f);' % (c(mx * P.PIN1[0], P.PIN1[1], s), 0.25 * s))
        for (x, y) in P.RES:
            L.append(r'\fill[yxterm] %s rectangle %s;' % (c(x - 0.62, y - 1.0, s), c(x + 0.62, y + 1.0, s)))
            L.append(r'\filldraw[fill=yxchip, draw=black, line width=0.3pt] %s rectangle %s;' % (c(x - 0.62, y - 0.6, s), c(x + 0.62, y + 0.6, s)))
        for (x, y) in P.CAPS:
            L.append(r'\fill[yxterm] %s rectangle %s;' % (c(x - 0.62, y - 1.0, s), c(x + 0.62, y + 1.0, s)))
            L.append(r'\filldraw[fill=yxcap, draw=black!60, line width=0.3pt] %s rectangle %s;' % (c(x - 0.62, y - 0.6, s), c(x + 0.62, y + 0.6, s)))
    return '\n'.join(L)


PRE = r'''\definecolor{yxpad}{HTML}{D9B44A}\definecolor{yxterm}{HTML}{C9CDD2}\definecolor{yxchip}{HTML}{2C2C30}\definecolor{yxcap}{HTML}{C9A26B}
\usepackage{pgfplots}\pgfplotsset{compat=1.18}'''


def write(name, body, border='6pt'):
    tex = TEMPLATE.replace('%BORDER%', border).replace('%PRE%', PRE).replace('%BODY%', body)
    open(TEX_DIR + '/' + name + '.tex', 'w').write(tex)
    print('wrote', name)


# ------------------------------------------------------------------ AS5600
def as_chip_pinout():
    pins_l = [('1', 'VDD5V', 'supply (module VCC)', 'used'), ('2', 'VDD3V3', 'internal LDO, decoupled on the module', 'aux'),
              ('3', 'OUT', 'analog angle output', 'used'), ('4', 'GND', 'ground', 'used')]
    pins_r = [('8', 'DIR', 'direction, tied to GND', 'used'), ('7', 'SCL', 'I²C clock', 'nc'),
              ('6', 'SDA', 'I²C data', 'nc'), ('5', 'PGO', 'program option', 'nc')]
    b = []
    b.append(r'\filldraw[fill=yxchip, draw=black, line width=1pt, rounded corners=2pt] (-1.6,-2.4) rectangle (1.6,2.4);')
    b.append(r'\fill[white!60!yxchip] (-1.05,1.85) circle (0.16);')
    b.append(r'\node[text=white, font=\bfseries, rotate=90] at (0,0) {AS5600};')
    ys = [1.8, 0.6, -0.6, -1.8]
    for (n, nm, desc, st), y in zip(pins_l, ys):
        col = 'yxaccent' if st == 'used' else ('yxgrey' if st == 'nc' else 'yxdark')
        b.append(r'\fill[yxterm] (-2.4,%.2f) rectangle (-1.6,%.2f);' % (y - 0.18, y + 0.18))
        b.append(r'\node[font=\small\bfseries, anchor=east] at (-2.5,%.2f) {%s};' % (y, n))
        b.append(r'\node[font=\small\bfseries, text=%s, anchor=east] at (-3.0,%.2f) {%s};' % (col, y + 0.13, nm))
        b.append(r'\node[font=\scriptsize, text=yxgrey, anchor=east] at (-3.0,%.2f) {%s};' % (y - 0.22, desc))
    for (n, nm, desc, st), y in zip(pins_r, ys):
        col = 'yxaccent' if st == 'used' else 'yxgrey'
        b.append(r'\fill[yxterm] (1.6,%.2f) rectangle (2.4,%.2f);' % (y - 0.18, y + 0.18))
        b.append(r'\node[font=\small\bfseries, anchor=west] at (2.5,%.2f) {%s};' % (y, n))
        b.append(r'\node[font=\small\bfseries, text=%s, anchor=west] at (3.0,%.2f) {%s};' % (col, y + 0.13, nm))
        b.append(r'\node[font=\scriptsize, text=yxgrey, anchor=west] at (3.0,%.2f) {%s};' % (y - 0.22, desc))
    b.append(r'\node[yx title, anchor=north] at (0,3.6) {AS5600 — SOIC-8, top view};')
    b.append(r'\node[font=\footnotesize, anchor=north] at (0,-2.8) {\textcolor{yxaccent}{\textbf{orange}}: wired in the YUXI encoder \quad \textbf{\color{yxdark}navy}: handled on the module \quad \textcolor{yxgrey}{\textbf{grey}}: unused};')
    write('as_chip_pinout', '\n'.join(b))


def as_breakout_top():
    s = S2
    b = [board2d('top', s)]
    # magnet axis cross
    b.append(r'\draw[yx axis, draw=yxaccent] %s -- %s; \draw[yx axis, draw=yxaccent] %s -- %s;' % (c(-4, 0), c(4, 0), c(0, -4), c(0, 4)))
    # dimensions
    w, h = 23.2, 22.65
    b.append(r'\draw[yx dim] %s -- %s node[midway, yx dimtext] {23.2};' % (c(-w / 2, -h / 2 - 2.6), c(w / 2, -h / 2 - 2.6)))
    b.append(r'\draw[yx ext] %s -- %s; \draw[yx ext] %s -- %s;' % (c(-w / 2, -h / 2 - 0.4), c(-w / 2, -h / 2 - 3.2), c(w / 2, -h / 2 - 0.4), c(w / 2, -h / 2 - 3.2)))
    b.append(r'\draw[yx dim] %s -- %s node[midway, yx dimtext, rotate=90] {22.65};' % (c(w / 2 + 2.6, -h / 2), c(w / 2 + 2.6, h / 2)))
    b.append(r'\draw[yx ext] %s -- %s; \draw[yx ext] %s -- %s;' % (c(w / 2 + 0.4, -h / 2), c(w / 2 + 3.2, -h / 2), c(w / 2 + 0.4, h / 2), c(w / 2 + 3.2, h / 2)))
    b.append(r'\draw[yx dim] %s -- %s node[midway, yx dimtext] {16.0};' % (c(-8, h / 2 + 2.2), c(8, h / 2 + 2.2)))
    b.append(r'\draw[yx ext] %s -- %s; \draw[yx ext] %s -- %s;' % (c(-8, 8 + 1.9), c(-8, h / 2 + 2.8), c(8, 8 + 1.9), c(8, h / 2 + 2.8)))
    b.append(r'\draw[yx dim] %s -- %s node[midway, yx dimtext, rotate=90] {16.0};' % (c(-w / 2 - 2.2, -8), c(-w / 2 - 2.2, 8)))
    b.append(r'\draw[yx ext] %s -- %s; \draw[yx ext] %s -- %s;' % (c(-8 - 1.9, -8), c(-w / 2 - 2.8, -8), c(-8 - 1.9, 8), c(-w / 2 - 2.8, 8)))
    b.append(r'\node[yx label, anchor=west] (n1) at %s {4 × Ø3.55 mounting holes};' % c(w / 2 + 5.2, 9.5))
    b.append(r'\draw[yx leader] %s -- (n1.west);' % c(8 + 1.5, 8 + 0.9))
    b.append(r'\node[font=\scriptsize\bfseries, text=yxaccent!40!white, fill=yxpcb, inner sep=1pt] at %s {magnet axis};' % c(0, -4.6))
    b.append(r'\node[yx label, anchor=west] (n3) at %s {7 pads, 2.54 mm pitch\\rows 13.5 mm apart};' % c(w / 2 + 5.2, -3.0))
    b.append(r'\draw[yx leader] %s -- (n3.west);' % c(6.75 + 0.9, -3.52))
    b.append(r'\node[yx title, anchor=south west] at %s {AS5600 breakout — top view, mm};' % c(-w / 2 - 3.0, h / 2 + 4.0))
    b.append(r'\node[yx note, anchor=north west] at %s {\parbox{9.5cm}{Pad labels show the most common layout. Suppliers differ — always follow the silkscreen on your board.}};' % c(-w / 2 - 3.0, -h / 2 - 4.2))
    write('as_breakout_top', '\n'.join(b))


def as_magnet_principle():
    b = []
    # PCB and chip (side section), scale 1 cm per mm
    b.append(r'\begin{scope}[x=0.9cm,y=0.9cm]')
    b.append(r'\filldraw[fill=yxpcb, draw=yxdark, line width=0.7pt] (-6,-1.6) rectangle (6,0);')
    b.append(r'\node[text=white, font=\small] at (-4.4,-0.8) {breakout PCB};')
    b.append(r'\filldraw[fill=yxchip, draw=black, line width=0.7pt] (-1.95,0.25) rectangle (1.95,1.9);')
    for sx in (-1, 1):
        b.append(r'\draw[yxterm, line width=1.8pt, line join=round] (%.2f,0.95) -- (%.2f,0.95) -- (%.2f,0.08) -- (%.2f,0.08);' % (sx * 1.95, sx * 2.35, sx * 2.65, sx * 3.1))
    b.append(r'\foreach \x in {-0.75,-0.25,0.25,0.75} {\fill[yxaccent] (\x,1.05) circle (0.09);}')
    b.append(r'\node[text=white, font=\scriptsize] at (0,0.6) {Hall array};')
    # magnet
    b.append(r'\filldraw[fill=yxmagN, draw=yxdark, line width=0.7pt] (-2,4.2) rectangle (0,6.2);')
    b.append(r'\filldraw[fill=yxmagS, draw=yxdark, line width=0.7pt] (0,4.2) rectangle (2,6.2);')
    b.append(r'\node[text=white, font=\bfseries\large] at (-1,5.2) {N}; \node[text=white, font=\bfseries\large] at (1,5.2) {S};')
    # field lines N->S under the magnet
    for k, dy in enumerate([0.5, 1.15, 1.9, 2.8]):
        b.append(r'\draw[yxgrey, line width=0.5pt, -{Stealth[length=1.6mm]}] (-1.3,4.2) .. controls (-1.3,%.2f) and (1.3,%.2f) .. (1.3,4.2);' % (4.2 - dy, 4.2 - dy))
    # axis + rotation
    b.append(r'\draw[yx axis, draw=yxdark!70] (0,-2.2) -- (0,7.6);')
    b.append(r'\draw[yx thin arrow, draw=yxblue, line width=1pt] (-1.4,7.0) arc[start angle=200, end angle=-20, x radius=1.5, y radius=0.45];')
    b.append(r'\node[font=\small, text=yxblue, anchor=west] at (1.6,7.2) {magnet turns with the 12 T gear};')
    # air gap dimension
    b.append(r'\draw[yx ext] (2.1,1.9) -- (4.6,1.9); \draw[yx ext] (2.1,4.2) -- (4.6,4.2);')
    b.append(r'\draw[yx dim] (4.3,1.9) -- (4.3,4.2) node[midway, right=2pt, font=\small, text=yxdark, align=left] {air gap\\\textbf{2.3 mm}};')
    b.append(r'\node[font=\small, anchor=west, align=left] at (2.3,5.4) {Ø4 × 2 mm, diametrically\\magnetised (N/S across the face)};')
    b.append(r'\node[font=\small, anchor=east, align=right] at (-2.4,1.2) {AS5600 measures the\\vertical field $B_z$ over its\\Hall array and computes\\the angle (CORDIC)};')
    b.append(r'\end{scope}')
    write('as_magnet_principle', '\n'.join(b))


def as_output_curve():
    b = r'''
\begin{axis}[width=13cm, height=6.2cm, xmin=0, xmax=720, ymin=0, axis y line*=left, axis x line*=bottom,
  xtick={0,90,...,720}, xticklabels={0,90,180,270,360,450,540,630,720}, ytick={0,1.65,3.3}, yticklabels={0 V,1.65 V,3.3 V}, ymax=4.0, xlabel={wheel (24 T gear) angle [°]},
  ylabel={OUT voltage}, label style={font=\small}, tick label style={font=\footnotesize}, grid=major, grid style={yxgrey!25}, clip=false]
  \addplot[yxblue, line width=1.6pt, mark=none] coordinates {(0,0) (180,3.3)};
  \addplot[yxblue, line width=1.6pt, mark=none] coordinates {(180,0) (360,3.3)};
  \addplot[yxblue, line width=1.6pt, mark=none] coordinates {(360,0) (540,3.3)};
  \addplot[yxblue, line width=1.6pt, mark=none] coordinates {(540,0) (720,3.3)};
  \foreach \x in {180,360,540} {\edef\temp{\noexpand\draw[yxaccent, dashed, line width=0.6pt] (axis cs:\x,0) -- (axis cs:\x,3.3);}\temp}
  \node[font=\footnotesize, text=yxaccent, anchor=west] at (axis cs:182,3.25) {wrap 4095 → 0};
  \draw[{Stealth}-{Stealth}, yxdark, line width=0.6pt] (axis cs:0,3.78) -- (axis cs:360,3.78) node[midway, fill=white, font=\footnotesize, inner sep=1pt] {1 wheel turn = 2 magnet turns};
\end{axis}
\begin{axis}[width=13cm, height=6.2cm, xmin=0, xmax=720, ymin=0, ymax=4.0/3.3*4095, axis y line*=right, axis x line=none,
  ytick={0,2048,4095}, yticklabels={0,2048,4095}, ylabel={ADC counts (12-bit)}, label style={font=\small}, tick label style={font=\footnotesize}]
  \addplot[draw=none] coordinates {(0,0)};
\end{axis}
\node[yx note, anchor=north west] at (0,-1.35) {\parbox{12cm}{Analog output is ratiometric to the supply (0 V … VDD). DIR tied to GND: the value rises when the magnet turns clockwise, seen from the magnet side. Direction of the wheel is reversed by the gear pair.}};
'''
    write('as_output_curve', b)


def as_block_diagram():
    b = r'''
\tikzset{blk/.style={draw=yxdark, fill=yxlight, rounded corners=2pt, minimum height=9mm, minimum width=17mm, font=\small, align=center, line width=0.6pt},
         sig/.style={-{Stealth[length=2mm]}, line width=0.8pt, draw=yxdark}}
\node[blk, fill=yxaccent!12] (hall) {Hall\\sensors};
\node[blk, right=6mm of hall] (afe) {Analog\\front-end + AGC};
\node[blk, right=6mm of afe] (adc) {12-bit\\A/D};
\node[blk, right=6mm of adc] (cordic) {ATAN\\(CORDIC)};
\node[blk, right=6mm of cordic] (filt) {Digital\\filter};
\node[blk, right=6mm of filt] (dac) {12-bit\\D/A};
\node[blk, right=6mm of dac, fill=yxblue!12] (out) {OUT\\pin 3};
\foreach \a/\b in {hall/afe, afe/adc, adc/cordic, cordic/filt, filt/dac, dac/out} {\draw[sig] (\a) -- (\b);}
\node[blk, below=8mm of cordic, minimum width=20mm] (dir) {DIR (pin 8)\\= GND};
\draw[sig] (dir) -- (cordic);
\node[blk, below=8mm of filt, minimum width=20mm, draw=yxgrey, text=yxgrey] (i2c) {I²C · OTP\\(not used)};
\draw[sig, draw=yxgrey, dashed] (i2c) -- (filt);
\node[yx note, anchor=north west] at ($(hall.south west)+(0,-0.6)$) {\parbox{5.2cm}{\raggedright Simplified from the ams AS5600 datasheet block diagram.}};
'''
    write('as_block_diagram', b)


# ------------------------------------------------------------------ overview signal chain
def ov_signal_chain():
    b = r'''
\tikzset{st/.style={draw=yxdark, fill=white, rounded corners=3pt, minimum height=17mm, text width=21mm, align=center, font=\small, line width=0.7pt},
         go/.style={-{Stealth[length=2.6mm,width=2mm]}, line width=1.2pt, draw=yxaccent}}
\node[st] (wh) {\textbf{Wheel}\\rolls on the field\\[2pt]\footnotesize 1 turn};
\node[st, right=7mm of wh, fill=yxgearA!25] (g1) {\textbf{24 T gear}\\clamped on the 6 mm axle};
\node[st, right=7mm of g1, fill=yxgearB!30] (g2) {\textbf{12 T gear}\\+ magnet\\[2pt]\footnotesize 2 turns};
\node[st, right=7mm of g2, fill=yxpcb!20] (as) {\textbf{AS5600}\\angle → 0…3.3 V};
\node[st, right=7mm of as, fill=yxblue!12] (mcu) {\textbf{MCU ADC}\\12-bit, tracks wrap-arounds};
\node[st, right=7mm of mcu, text width=27mm] (d) {\textbf{Distance}\\Δs = π·D·Δn / 8192};
\foreach \a/\b/\t in {wh/g1/axle, g1/g2/{2 : 1}, g2/as/field, as/mcu/OUT, mcu/d/counts} {\draw[go] (\a) -- node[above=1pt, font=\scriptsize, text=yxgrey] {\t} (\b);}
\node[yx note, anchor=north west] at ($(wh.south west)+(0,-0.35)$) {D — wheel diameter; Δn — change of the ADC reading, wrap-arounds included. 2 × 4096 = 8192 counts per wheel turn.};
'''
    write('ov_signal_chain', b)


# ------------------------------------------------------------------ electronics steps (2D)
def asm_e1_remove_r4():
    s = S2
    b = [r'\node[yx badge] (bdg) at (-5.3,6.9) {E1};', r'\node[yx title, right=2.5mm of bdg] {Remove resistor R4};',
         board2d('top', s)]
    # magnifier inset
    b.append(r'''
\begin{scope}[shift={(8.6,0.6)}]
  \fill[white] (0,0) circle (2.3); \draw[yxdark, line width=1.2pt] (0,0) circle (2.3);
  \fill[yxpcb] (0,0) circle (2.2);
  \fill[yxterm] (-1.05,-0.55) rectangle (-0.45,0.55); \fill[yxterm] (0.45,-0.55) rectangle (1.05,0.55);
  \filldraw[fill=yxchip, draw=black] (-0.45,-0.55) rectangle (0.45,0.55);
  \node[text=white, font=\bfseries] at (0,1.05) {R4};
  \draw[yxaccent, line width=2.2pt] (-1.3,-0.9) -- (1.3,0.9); \draw[yxaccent, line width=2.2pt] (-1.3,0.9) -- (1.3,-0.9);
  \draw[line width=4pt, yxdark, line cap=round] (1.65,-1.65) -- (2.7,-2.7);
\end{scope}''')
    rx, ry = P.R4_POS
    b.append(r'\draw[yxaccent, line width=1.4pt] %s circle (%.3f);' % (c(rx, ry), 1.55 * s))
    b.append(r'\draw[yx leader, -{Stealth[length=2mm]}] (6.3,0.2) .. controls (4.6,-0.4) and %s .. %s;' % (c(rx + 3.2, ry + 3.4), c(rx + 1.0, ry + 1.2)))
    b.append(r'\node[yx note, anchor=north west] at (6.3,-2.2) {\parbox{5.2cm}{\raggedright Find the 0805 resistor marked \textbf{R4} on the silkscreen. Heat both ends and lift it off. Keep it away from the build.}};')
    b.append(r'\node[yx note, anchor=north west] at (-5.2,-5.4) {\parbox{10cm}{Component positions vary between suppliers; use the printed R-numbers on your board.}};')
    write('asm_e1_remove_r4', '\n'.join(b))


def asm_e2_dir_gnd():
    """main option: jumper on the top side, routed around the chip."""
    s = S2
    b = [r'\node[yx badge] (bdg) at (-5.3,6.9) {E2};', r'\node[yx title, right=2.5mm of bdg] {Tie DIR to GND (top side)};',
         board2d('top', s, highlight=('DIR', 'GND'))]
    xg, yg = P.PADS_SIG[2][0], P.PADS_SIG[2][1]; xd, yd = P.PAD_DIR[0], P.PAD_DIR[1]
    # DIR -> out to the right edge, down, under the chip (above the lower component row), up the left edge -> GND
    b.append(r'\draw[yxblack, line width=3.2pt, line cap=round, line join=round, rounded corners=%.3fcm] %s -- %s -- %s -- %s -- %s -- %s;'
             % (1.2 * S2, c(xd, yd), c(9.5, yd), c(9.5, -5.0), c(-9.5, -5.0), c(-9.5, yg), c(xg, yg)))
    b.append(r'\fill[yxterm] %s circle (%.3f); \fill[yxterm] %s circle (%.3f);' % (c(xg, yg), 0.3 * S2, c(xd, yd), 0.3 * S2))
    b.append(r'\node[yx label, anchor=west] (j) at (6.2,1.6) {thin wire jumper around\\the chip: DIR \textrightarrow\ GND};')
    b.append(r'\draw[yx leader] %s -- (j.west);' % c(9.5, 1.2))
    b.append(r'\node[yx tag, anchor=north west] at (-5.2,5.9) {TOP VIEW};')
    b.append(r'\node[yx warn, anchor=north west] at (6.2,0.4) {\parbox{5.4cm}{\raggedright\textbf{\color{yxaccent}!}\enspace Keep the wire and its solder joints \textbf{lower than the chip}. The magnet gear spins about 2 mm above it.}};')
    b.append(r'\node[yx note, anchor=north west] at (6.2,-1.9) {\parbox{5.4cm}{\raggedright Press the wire flat against the board and route it around the chip, never across it. DIR must never float.}};')
    b.append(r'\node[yx note, anchor=north west] at (-5.2,-5.4) {\parbox{10cm}{Pad order follows the common module layout — check your silkscreen.}};')
    write('asm_e2_dir_gnd', '\n'.join(b))


def asm_e2_dir_gnd_bottom():
    """reserve option: jumper on the bottom side."""
    s = S2
    b = [r'\node[yx tag] (bdg) at (-4.6,6.9) {RESERVE OPTION};', r'\node[yx title, right=2.5mm of bdg] {DIR to GND on the bottom side};',
         board2d('bottom', s, highlight=('DIR', 'GND'))]
    xg, yg = -P.PADS_SIG[2][0], P.PADS_SIG[2][1]; xd, yd = -P.PAD_DIR[0], P.PAD_DIR[1]
    b.append(r'\draw[yxblack, line width=3.2pt, line cap=round, line join=round, rounded corners=%.3fcm] %s -- %s -- %s -- %s -- %s;'
             % (1.2 * S2, c(xg, yg), c(xg, -5.4), c(-9.7, -5.4), c(-9.7, yd), c(xd, yd)))
    b.append(r'\fill[yxterm] %s circle (%.3f); \fill[yxterm] %s circle (%.3f);' % (c(xg, yg), 0.3 * S2, c(xd, yd), 0.3 * S2))
    b.append(r'\node[yx label, anchor=west] (j) at (6.2,-0.6) {wire jumper across\\the board: DIR \textrightarrow\ GND};')
    b.append(r'\draw[yx leader] %s -- (j.west);' % c(3.0, -5.4))
    b.append(r'\node[yx tag, anchor=north west] at (-5.2,5.9) {BOTTOM VIEW};')
    b.append(r'\node[yx note, anchor=north west] at (6.2,-2.0) {\parbox{5.4cm}{\raggedright Use only if the top side doesn’t work for you. On the bottom the jumper lies where the board is mounted, so keep it as flat as possible.}};')
    b.append(r'\node[yx note, anchor=north west] at (-5.2,-5.4) {\parbox{10cm}{Bottom view is mirrored. Pad order follows the common module layout — check your silkscreen.}};')
    write('asm_e2_dir_gnd_bottom', '\n'.join(b))


# ------------------------------------------------------------------ applications (2D)
def app_robot_layout():
    b = r'''
\tikzset{pod/.style={draw=yxdark, fill=yxhousing, rounded corners=1.5pt, line width=0.7pt},
         wh/.style={draw=yxdark, fill=yxblack, line width=0.5pt, rounded corners=1pt}}
% chassis
\filldraw[fill=yxlight, draw=yxdark, line width=1.2pt, rounded corners=6pt] (-4.5,-4.5) rectangle (4.5,4.5);
\foreach \x/\y in {-4.5/3.2,4.5/3.2,-4.5/-3.2,4.5/-3.2} {\filldraw[fill=yxdark!70, draw=yxdark] ($(\x,\y)+(-0.45,-0.9)$) rectangle ($(\x,\y)+(0.45,0.9)$);}
\node[font=\small, text=yxgrey] at (0,4.0) {robot chassis (top view)};
% X pod: wheel rolls along x
\filldraw[pod] (-2.6,-2.5) rectangle (-0.9,-1.4); \filldraw[wh] (-2.25,-2.95) rectangle (-1.25,-2.6);
\node[font=\scriptsize\bfseries] at (-1.75,-1.95) {X pod};
\draw[yx arrow] (-2.6,-3.45) -- (-0.6,-3.45) node[right, font=\small\itshape, text=yxaccent] {x};
% Y pod: wheel rolls along y
\filldraw[pod] (1.4,0.2) rectangle (2.5,1.9); \filldraw[wh] (2.6,0.55) rectangle (2.95,1.55);
\node[font=\scriptsize\bfseries, rotate=90] at (1.95,1.05) {Y pod};
\draw[yx arrow] (3.45,0.0) -- (3.45,2.0) node[above, font=\small\itshape, text=yxaccent] {y};
% pinpoint
\filldraw[fill=yxblue!15, draw=yxblue, line width=0.8pt, rounded corners=2pt] (-0.9,0.5) rectangle (0.6,1.6);
\node[font=\scriptsize, align=center] at (-0.15,1.05) {Pinpoint\\computer};
\draw[yxred, line width=0.8pt] (-1.75,-1.4) .. controls (-1.75,-0.3) and (-1.2,0.2) .. (-0.9,0.8);
\draw[yxred, line width=0.8pt] (1.4,1.05) -- (0.6,1.05);
\draw[yxdark, line width=0.8pt, dashed] (0.6,1.4) -- (1.6,3.0) node[above, font=\scriptsize, align=center] {I²C to the robot controller};
% heading
\draw[yx thin arrow, draw=yxblue] (-3.2,2.2) arc[start angle=200, end angle=-40, radius=0.7];
\node[font=\scriptsize, text=yxblue, align=center] at (-2.65,3.35) {heading from\\the IMU};
'''
    write('app_robot_layout', b)


def app_wiring():
    b = r'''
\tikzset{mod/.style={draw=yxdark, fill=white, rounded corners=3pt, line width=0.8pt, minimum width=3.4cm, minimum height=2.6cm, align=center, font=\small},
         w/.style={line width=1.6pt}}
\node[mod, fill=yxpcb!12, minimum width=3.9cm, text width=2.2cm, align=left] (ex) at (-0.25,2.2) {\textbf{Encoder X}\\\footnotesize AS5600 breakout\hspace*{1.4cm}};
\node[mod, fill=yxpcb!12, minimum width=3.9cm, text width=2.2cm, align=left] (ey) at (-0.25,-2.2) {\textbf{Encoder Y}\\\footnotesize AS5600 breakout\hspace*{1.4cm}};
\node[mod, fill=yxblue!10, minimum height=6.6cm, minimum width=3.8cm] (mcu) at (9.5,0) {};
\node[font=\small\bfseries, anchor=north] at (9.5,3.0) {Pinpoint computer};
\foreach \n/\y in {3V3/1.6, ADC X/0.8, ADC Y/0.0, GND/-1.2} {\node[font=\small\bfseries, anchor=west] at (7.75,\y) {\n};}
% XH connectors drawn as small blocks
\foreach \e/\yy in {x/2.2, y/-2.2} {
  \filldraw[fill=yxlight, draw=yxdark] (3.6,\yy-0.55) rectangle (4.3,\yy+0.55);
  \filldraw[fill=yxlight, draw=yxdark] (4.4,\yy-0.55) rectangle (5.1,\yy+0.55);
  \node[font=\tiny, align=center] at (4.35,\yy+0.85) {XH 3-pin};
}
\foreach \e/\yy in {x/2.2, y/-2.2} {
  \draw[w, yxred] (1.7,\yy+0.35) -- (3.6,\yy+0.35); \draw[w, yxyellow] (1.7,\yy) -- (3.6,\yy); \draw[w, yxblack] (1.7,\yy-0.35) -- (3.6,\yy-0.35);
  \node[font=\scriptsize, anchor=east] at (1.65,\yy+0.35) {VCC}; \node[font=\scriptsize, anchor=east] at (1.65,\yy) {OUT}; \node[font=\scriptsize, anchor=east] at (1.65,\yy-0.35) {GND};
}
\draw[w, yxred] (5.1,2.55) -- (6.6,2.55) -- (6.6,1.6) -- (7.75,1.6);
\draw[w, yxyellow] (5.1,2.2) -- (7.0,2.2) -- (7.0,0.8) -- (7.75,0.8);
\draw[w, yxblack] (5.1,1.85) -- (6.2,1.85) -- (6.2,-1.2) -- (7.75,-1.2);
\draw[w, yxred] (5.1,-1.85) -- (6.6,-1.85) -- (6.6,1.6);
\draw[w, yxyellow] (5.1,-2.2) -- (7.0,-2.2) -- (7.0,0.0) -- (7.75,0.0);
\draw[w, yxblack] (5.1,-2.55) -- (6.2,-2.55) -- (6.2,-1.2);
\fill[yxred] (6.6,1.6) circle (2.2pt); \fill[yxblack] (6.2,-1.2) circle (2.2pt);
\node[yx note, anchor=north west] at (-1.7,-3.8) {\parbox{12.5cm}{3.3 V supply only. The AS5600 analog output is ratiometric to the supply, so encoder and ADC share the same 3V3 rail. Each encoder uses one ADC channel.}};
'''
    write('app_wiring', b)


def asm_mcu_pinout():
    b = r"""
\tikzset{mod/.style={draw=yxdark, rounded corners=3pt, line width=0.8pt},
         w/.style={line width=1.8pt},
         num/.style={circle, fill=yxaccent, text=white, font=\scriptsize\bfseries, inner sep=0pt, minimum size=4.4mm},
         pin/.style={font=\small\bfseries, anchor=west}}
% encoder
\filldraw[mod, fill=yxhousing!40] (-1.9,-1.9) rectangle (1.6,1.9);
\node[font=\small\bfseries, anchor=north west] at (-1.75,1.75) {YUXI Encoder};
\node[font=\scriptsize, text=yxgrey, anchor=north west, align=left] at (-1.75,1.25) {AS5600, R4 removed,\\DIR tied to GND};
\foreach \t/\y in {VCC/0.6, OUT/-0.15, GND/-1.1} {\node[font=\scriptsize\bfseries, anchor=east] at (1.5,\y) {\t};}
% XH plug
\filldraw[fill=yxlight, draw=yxdark, line width=0.6pt, rounded corners=1pt] (1.6,-1.45) rectangle (2.35,0.95);
\foreach \n/\y in {1/0.6, 2/-0.15, 3/-1.1} {\node[font=\tiny\bfseries, text=yxgrey] at (1.97,\y) {\n};}
\node[font=\scriptsize, text=yxgrey, anchor=south] at (1.97,1.0) {XH};
% microcontroller
\filldraw[mod, fill=yxblue!8] (7.3,-1.9) rectangle (12.2,1.9);
\node[font=\small\bfseries, anchor=north east] at (12.05,1.75) {Microcontroller};
\node[pin] at (7.4,0.6) {3.3 V};
\node[pin] at (7.4,-0.15) {ADC pin};
\node[font=\scriptsize, text=yxgrey, anchor=west] at (7.4,-0.5) {(analog input)};
\node[pin] at (7.4,-1.1) {GND};
\filldraw[fill=white, draw=yxblue, line width=0.7pt, rounded corners=2pt] (9.9,-0.6) rectangle (11.9,0.3);
\node[font=\scriptsize\bfseries, text=yxblue] at (10.9,-0.15) {ADC};
\draw[yxblue, line width=0.7pt, -{Stealth[length=1.6mm]}] (9.05,-0.15) -- (9.9,-0.15);
\draw[yxblue, line width=0.7pt, dashed, -{Stealth[length=1.6mm]}] (8.45,0.6) -| node[pos=0.3, above, font=\scriptsize, text=yxblue] {reference} (10.9,0.3);
% wires
\draw[w, yxred] (2.35,0.6) -- (7.3,0.6);
\draw[w, yxyellow] (2.35,-0.15) -- (7.3,-0.15);
\draw[w, yxblack] (2.35,-1.1) -- (7.3,-1.1);
\node[num] at (4.8,0.6) {1};
\node[num] at (4.8,-0.15) {2};
\node[num] at (4.8,-1.1) {3};
\node[num] at (11.6,-1.15) {4};
\node[font=\scriptsize, text=yxgrey, anchor=east] at (11.3,-1.15) {read $\geq$ 1 kHz};
% legend
\node[yx note, anchor=north west, align=left] at (-1.9,-2.25) {\parbox{14cm}{\raggedright
\textcolor{yxaccent}{\textbf{1}}\enspace 3.3 V only, from the same rail as the ADC reference\qquad
\textcolor{yxaccent}{\textbf{2}}\enspace an analog-capable pin, one per encoder\\[2pt]
\textcolor{yxaccent}{\textbf{3}}\enspace common ground with the microcontroller\qquad
\textcolor{yxaccent}{\textbf{4}}\enspace sample every encoder at least every 1 ms}};
"""
    write('asm_mcu_pinout', b)


if __name__ == '__main__':
    for fn in [as_chip_pinout, as_breakout_top, as_magnet_principle, as_output_curve, as_block_diagram, ov_signal_chain,
               asm_e1_remove_r4, asm_e2_dir_gnd, asm_e2_dir_gnd_bottom, app_robot_layout, app_wiring, asm_mcu_pinout]:
        fn()
