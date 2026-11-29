"""Annotation helpers producing TikZ code (paper cm coordinates)."""
import numpy as np


def tex_escape(s):
    return s


def leader(fig, p3, text, dx, dy, anchor=None, style='yx label', elbow=False):
    u, v = fig.P(p3)
    x, y = u + dx, v + dy
    if anchor is None:
        anchor = 'west' if dx >= 0 else 'east'
    if elbow:
        return (r'\draw[yx leader] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) node[%s,anchor=%s] {%s};'
                % (u, v, x - (0.35 if dx >= 0 else -0.35), y, x, y, style, anchor, text))
    return r'\draw[yx leader] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,anchor=%s] {%s};' % (u, v, x, y, style, anchor, text)


def leader_to(fig, p3, xy, text, anchor='west', style='yx label'):
    u, v = fig.P(p3)
    return r'\draw[yx leader] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,anchor=%s] {%s};' % (u, v, xy[0], xy[1], style, anchor, text)


def arrow(fig, a3, b3, style='yx arrow'):
    return r'\draw[%s] %s -- %s;' % (style, fig.Pc(a3), fig.Pc(b3))


def axis(fig, a3, b3):
    return r'\draw[yx axis] %s -- %s;' % (fig.Pc(a3), fig.Pc(b3))


def badge(x, y, n, title, sub=None):
    s = r'\node[yx badge] (bdg) at (%.3f,%.3f) {%s};' % (x, y, n)
    s += r'\node[yx title, right=2.5mm of bdg] (ttl) {%s};' % title
    if sub:
        s += r'\node[yx note, anchor=north west] at ($(ttl.south west)+(0,-0.05)$) {%s};' % sub
    return s


def partsbox(x, y, items, title='You need', width=None, anchor='north west', icon_h=0.9):
    """items: list of (icon_pdf or None, qty, text). Box top-left at (x,y)."""
    rows = []
    for icon, qty, txt in items:
        ic = r'\includegraphics[height=%.2fcm]{%s}' % (icon_h, icon) if icon else ''
        rows.append(r'\parbox[c]{%.2fcm}{\centering %s} & {\bfseries %s} & %s \\' % (icon_h * 1.6, ic, qty, txt))
    tab = (r'\renewcommand{\arraystretch}{1.25}\begin{tabular}{@{}c@{\hspace{2mm}}r@{\hspace{2mm}}l@{}}'
           + r'\multicolumn{3}{@{}l}{\footnotesize\bfseries\color{yxgrey}\MakeUppercase{%s}}\\[1pt]' % title
           + ''.join(rows) + r'\end{tabular}')
    return r'\node[yx box, inner sep=2.5mm, anchor=%s, font=\small] at (%.3f,%.3f) {%s};' % (anchor, x, y, tab)


def note(x, y, text, anchor='north west', style='yx note', width=None):
    if width:
        text = r'\parbox{%.2fcm}{\raggedright %s}' % (width, text)
    return r'\node[%s, anchor=%s] at (%.3f,%.3f) {%s};' % (style, anchor, x, y, text)


def warn(x, y, text, width=5.0, anchor='north west'):
    return (r'\node[yx warn, anchor=%s] at (%.3f,%.3f) {\parbox{%.2fcm}{\raggedright\textbf{\color{yxaccent}!}\enspace %s}};'
            % (anchor, x, y, width, text))


def check(x, y, text, width=5.0, anchor='north west'):
    return (r'\node[yx box, fill=yxok!8, draw=yxok!50, inner sep=3pt, anchor=%s, font=\small] at (%.3f,%.3f) '
            r'{\parbox{%.2fcm}{\raggedright\textcolor{yxok}{\textbf{\checkmark}}\enspace %s}};' % (anchor, x, y, width, text))


def balloon(fig, p3, n, dx, dy):
    u, v = fig.P(p3)
    return (r'\draw[yx leader] (%.3f,%.3f) -- (%.3f,%.3f) node[circle, draw=yxdark, fill=white, line width=0.6pt, '
            r'font=\small\bfseries, inner sep=0pt, minimum size=5.2mm] {%s};' % (u, v, u + dx, v + dy, n))
