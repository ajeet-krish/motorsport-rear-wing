#!/usr/bin/env python3
"""Generate the 3-sheet ASME Y14.5-2018 A3 drawing package for the GT swan-neck rear wing Rev B release.
Run with: uv run --with reportlab --with pymupdf python scripts/generate_drawings.py
"""

import os, json, math, sys
import numpy as np
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, black, white, HexColor
import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "scripts")
OUT = os.path.join(ROOT, "drawings")
os.makedirs(OUT, exist_ok=True)
GEOM = json.load(open(os.path.join(SCR, "drawing_geometry.json")))
METRICS = json.load(open(os.path.join(SCR, "variant_metrics.json")))
ISO_CLIPS = {
    "assembly": [518.24, 148.8, 875.44, 373.52],
    "upright": [530.72, 92.0, 766.24, 337.84],
    "clevis": [750.88, 110.24, 1013.52, 277.36],
}
PW, PH = 420.0, 297.0
GRAY = Color(0.45, 0.45, 0.45)
LGRAY = Color(0.72, 0.72, 0.72)
DARK = Color(0.05, 0.05, 0.05)


# ---------------- low level helpers ----------------
def pt(v):
    return v * mm


class Sheet:
    def __init__(self, path):
        self.c = rl_canvas.Canvas(path, pagesize=(PW * mm, PH * mm), pageCompression=1)
        self.c.setTitle(os.path.basename(path))
        self.c.setAuthor("Ajeet Krishnasamy")
        self.c.setLineJoin(1)
        self.c.setLineCap(0)

    def line(self, x1, y1, x2, y2, w=0.25, col=black, dash=None):
        c = self.c
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth(pt(w))
        if dash:
            c.setDash([pt(d) for d in dash], 0)
        c.line(pt(x1), pt(y1), pt(x2), pt(y2))
        c.restoreState()

    def rect(self, x, y, w, h, lw=0.35, col=black, fill=None):
        c = self.c
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth(pt(lw))
        if fill is not None:
            c.setFillColor(fill)
            c.rect(pt(x), pt(y), pt(w), pt(h), stroke=1, fill=1)
        else:
            c.rect(pt(x), pt(y), pt(w), pt(h), stroke=1, fill=0)
        c.restoreState()

    def poly(self, pts, closed=False, w=0.25, col=black, fill=None, dash=None):
        if len(pts) < 2:
            return
        c = self.c
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth(pt(w))
        if dash:
            c.setDash([pt(d) for d in dash], 0)
        p = c.beginPath()
        p.moveTo(pt(pts[0][0]), pt(pts[0][1]))
        for x, y in pts[1:]:
            p.lineTo(pt(x), pt(y))
        if closed:
            p.close()
        if fill is not None:
            c.setFillColor(fill)
            c.drawPath(p, stroke=1, fill=1)
        else:
            c.drawPath(p, stroke=1, fill=0)
        c.restoreState()

    def circle(self, x, y, r, w=0.25, col=black, fill=None, dash=None):
        c = self.c
        c.saveState()
        c.setStrokeColor(col)
        c.setLineWidth(pt(w))
        if dash:
            c.setDash([pt(d) for d in dash], 0)
        if fill is not None:
            c.setFillColor(fill)
            c.circle(pt(x), pt(y), pt(r), stroke=1, fill=1)
        else:
            c.circle(pt(x), pt(y), pt(r), stroke=1, fill=0)
        c.restoreState()

    def text(
        self,
        x,
        y,
        s,
        size=6.0,
        bold=False,
        anchor="l",
        angle=0,
        col=black,
        font=None,
        mask=False,
    ):
        c = self.c
        c.saveState()
        c.setFillColor(col)
        f = font or ("Helvetica-Bold" if bold else "Helvetica")
        c.setFont(f, size)
        c.translate(pt(x), pt(y))
        c.rotate(angle)
        if mask and s:
            tw = c.stringWidth(s, f, size)
            pad = 1.4
            if anchor == "c":
                x0, y0 = -tw / 2 - pad, 0
            elif anchor == "r":
                x0, y0 = -tw - pad, 0
            else:
                x0, y0 = -pad, 0
            c.saveState()
            c.setFillColor(white)
            c.rect(
                x0,
                y0 - size * 0.25 - pad,
                tw + 2 * pad,
                size * 1.05 + 2 * pad,
                stroke=0,
                fill=1,
            )
            c.restoreState()
            c.setFillColor(col)
        if anchor == "c":
            c.drawCentredString(0, 0, s)
        elif anchor == "r":
            c.drawRightString(0, 0, s)
        else:
            c.drawString(0, 0, s)
        c.restoreState()

    def arrow(self, x, y, ang, size=2.0, halfw=0.55, col=black, filled=True):
        # tip at x,y pointing along ang (deg CCW)
        a = math.radians(ang)
        dx = math.cos(a)
        dy = math.sin(a)
        px = -dy
        py = dx
        bx = x - dx * size
        by = y - dy * size
        p1 = (bx + px * halfw, by + py * halfw)
        p2 = (bx - px * halfw, by - py * halfw)
        c = self.c
        c.saveState()
        c.setFillColor(col)
        c.setStrokeColor(col)
        c.setLineWidth(0.3)
        p = c.beginPath()
        p.moveTo(pt(x), pt(y))
        p.lineTo(pt(p1[0]), pt(p1[1]))
        p.lineTo(pt(p2[0]), pt(p2[1]))
        p.close()
        c.drawPath(p, stroke=0, fill=1 if filled else 0)
        c.restoreState()

    def save(self):
        self.c.showPage()
        self.c.save()


# ---------------- annotation helpers ----------------
def dim_h(
    sh,
    x1,
    x2,
    y,
    text,
    from1=None,
    from2=None,
    side="in",
    tsize=5.6,
    dy=0.9,
    ext_over=1.5,
    gap=0.8,
    txt_center=None,
    txt_dx=0,
):
    # horizontal dimension between x1,x2 at line height y; extension lines start at from1/from2 y values
    for xx, ff in ((x1, from1), (x2, from2)):
        if ff is not None:
            sgn = 1 if y > ff else -1
            y0 = ff + sgn * gap
            y1 = y + sgn * ext_over
            sh.line(xx, y0, xx, y1, 0.25, GRAY)
    sh.line(x1, y, x2, y, 0.25, black)
    if side == "in":
        sh.arrow(x1, y, 0)
        sh.arrow(x2, y, 180)
    else:
        # outside arrows
        outlen = 4.0
        sh.line(x1 - outlen, y, x1, y, 0.25, black)
        sh.arrow(x1, y, 0)
        sh.line(x2, y, x2 + outlen, y, 0.25, black)
        sh.arrow(x2, y, 180)
    xc = (x1 + x2) / 2 + txt_dx if txt_center is None else txt_center
    sh.text(xc, y + dy, text, tsize, anchor="c")


def dim_v(
    sh,
    y1,
    y2,
    x,
    text,
    from1=None,
    from2=None,
    side="in",
    tsize=5.6,
    dx=0.9,
    ext_over=1.5,
    gap=0.8,
    txt_center=None,
    anchor="c",
):
    for yy, ff in ((y1, from1), (y2, from2)):
        if ff is not None:
            sgn = 1 if x > ff else -1
            x0 = ff + sgn * gap
            x1 = x + sgn * ext_over
            sh.line(x0, yy, x1, yy, 0.25, GRAY)
    sh.line(x, y1, x, y2, 0.25, black)
    if side == "in":
        sh.arrow(x, y1, -90)
        sh.arrow(x, y2, 90)
    else:
        outlen = 4.0
        sh.line(x, y1 - outlen, x, y1, 0.25, black)
        sh.arrow(x, y1, -90)
        sh.line(x, y2, x, y2 + outlen, 0.25, black)
        sh.arrow(x, y2, 90)
    yc = (y1 + y2) / 2 if txt_center is None else txt_center
    if text:
        size_mm = tsize * 0.3528
        if dx >= 0:
            xb = x + max(abs(dx), 0.80 * size_mm + 0.45)
        else:
            xb = x - max(abs(dx), 0.25 * size_mm + 0.45)
        sh.text(xb, yc, text, tsize, anchor=anchor, angle=90)


def dim_aligned(sh, p1, p2, offset, text, tsize=5.6, side="in", ext_over=1.5):
    x1, y1 = p1
    x2, y2 = p2
    dx = x2 - x1
    dy = y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    ox, oy = offset * nx, offset * ny
    a1 = (x1 + ox, y1 + oy)
    a2 = (x2 + ox, y2 + oy)
    for (x, y), (ax, ay) in zip(((x1, y1), (x2, y2)), (a1, a2)):
        sh.line(x + ox * 0.1, y + oy * 0.1, ax + ox * 0.15, ay + oy * 0.15, 0.25, GRAY)
    sh.line(a1[0], a1[1], a2[0], a2[1], 0.25, black)
    ang = math.degrees(math.atan2(dy, dx))
    if side == "in":
        sh.arrow(a1[0], a1[1], ang + 180)
        sh.arrow(a2[0], a2[1], ang)
    else:
        sh.arrow(a1[0], a1[1], ang)
        sh.arrow(a2[0], a2[1], ang + 180)
    mx = (a1[0] + a2[0]) / 2
    my = (a1[1] + a2[1]) / 2
    # text perpendicular offset with white break so the dimension line never strikes digits
    gap = 1.35
    tx = mx + nx * (gap if offset >= 0 else -gap)
    ty = my + ny * (gap if offset >= 0 else -gap)
    sh.text(
        tx,
        ty,
        text,
        tsize,
        anchor="c",
        angle=ang if ang <= 90 and ang >= -90 else ang - 180,
        mask=True,
    )


def leader(sh, pts, text, tsize=5.6, align="l", dy=0.0, dots=None):
    # pts[0] is arrow anchor at feature; rest polyline to text shoulder
    for i in range(len(pts) - 1):
        sh.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.25, black)
    a = math.degrees(math.atan2(pts[0][1] - pts[1][1], pts[0][0] - pts[1][0]))
    sh.arrow(pts[0][0], pts[0][1], a, size=1.8, halfw=0.5)
    tx, ty = pts[-1]
    if align == "l":
        sh.text(tx + 1.0, ty + dy, text, tsize, anchor="l")
    elif align == "r":
        sh.text(tx - 1.0, ty + dy, text, tsize, anchor="r")
    else:
        sh.text(tx, ty + dy, text, tsize, anchor="c")


def hatch_polylines(loops, spacing=1.3, angle=45):
    # loops list of arrays (material polygons, disjoint or holes handled via even-odd across all loops)
    allpts = np.vstack(loops)
    minx, miny = allpts.min(0)
    maxx, maxy = allpts.max(0)
    ang = math.radians(angle)
    d = np.array([math.cos(ang), math.sin(ang)])
    n = np.array([-d[1], d[0]])
    corners = [
        np.array([minx, miny]),
        np.array([maxx, miny]),
        np.array([maxx, maxy]),
        np.array([minx, maxy]),
    ]
    ds = [float(np.dot(c, n)) for c in corners]
    dmin, dmax = min(ds), max(ds)
    lines = []
    k = dmin + spacing * 0.5
    while k < dmax:
        base = n * k
        # project loops intersections with line n.p = k
        ts = []
        for lp in loops:
            P = np.asarray(lp)
            m = len(P)
            for i in range(m):
                a = P[i]
                b = P[(i + 1) % m]
                na = float(np.dot(a, n)) - k
                nb = float(np.dot(b, n)) - k
                if na * nb < 0:
                    t = na / (na - nb)
                    p = a + t * (b - a)
                    ts.append(float(np.dot(p, d)))
        ts.sort()
        for i in range(0, len(ts) - 1, 2):
            if ts[i + 1] - ts[i] > 0.15:
                p0 = base + d * ts[i]
                p1 = base + d * ts[i + 1]
                lines.append((p0.tolist(), p1.tolist()))
        k += spacing
    return lines


def draw_hatch(sh, loops, spacing=1.1, angle=45, col=GRAY, w=0.18, xf=None):
    for p0, p1 in hatch_polylines(loops, spacing, angle):
        if xf is not None:
            p0 = xf(p0[0], p0[1])
            p1 = xf(p1[0], p1[1])
        sh.line(p0[0], p0[1], p1[0], p1[1], w, col)


def centerline(sh, x1, y1, x2, y2, w=0.25):
    sh.line(x1, y1, x2, y2, w, GRAY, dash=[6.0, 1.4, 1.0, 1.4])


# GD&T symbol drawers in a cell centered cx,cy, size s (mm)
def gdt_symbol(sh, cx, cy, kind, s=2.6, lw=0.28):
    c = sh.c
    if kind == "position":
        sh.circle(cx, cy, s * 0.48, lw)
        sh.circle(cx, cy, s * 0.20, lw)
        sh.line(cx - s * 0.85, cy, cx + s * 0.85, cy, lw)
        sh.line(cx, cy - s * 0.85, cx, cy + s * 0.85, lw)
    elif kind == "perpendicularity":
        sh.line(cx - s * 0.55, cy - s * 0.5, cx - s * 0.55, cy + s * 0.55, lw)
        sh.line(cx - s * 0.85, cy - s * 0.5, cx + s * 0.85, cy - s * 0.5, lw)
    elif kind == "flatness":
        p = [
            (cx - s * 0.65, cy - s * 0.35),
            (cx - s * 0.15, cy - s * 0.35),
            (cx + s * 0.65, cy + s * 0.35),
            (cx + s * 0.15, cy + s * 0.35),
        ]
        sh.poly(p, True, lw)
    elif kind == "parallelism":
        for off in (-0.3, 0.3):
            sh.line(
                cx - s * 0.55 + off * s,
                cy - s * 0.5,
                cx - s * 0.05 + off * s,
                cy + s * 0.5,
                lw,
            )
    elif kind == "profile":
        c.saveState()
        c.setLineWidth(pt(lw))
        c.setStrokeColor(black)
        p = c.beginPath()
        p.arc(
            pt(cx - s * 0.7),
            pt(cy - s * 0.5),
            pt(cx + s * 0.7),
            pt(cy + s * 0.7),
            startAng=-55,
            extent=200,
        )
        c.drawPath(p, stroke=1, fill=0)
        c.restoreState()
        sh.line(cx - s * 0.75, cy - s * 0.45, cx + s * 0.75, cy - s * 0.45, lw)
    elif kind == "coaxiality":
        sh.circle(cx, cy, s * 0.65, lw)
        sh.circle(cx, cy, s * 0.34, lw)
    elif kind == "symmetry":
        for dy in (-0.45, 0, 0.45):
            x0 = cx - s * 0.7 if dy != 0 else cx - s * 0.85
            x1 = cx + s * 0.7 if dy != 0 else cx + s * 0.85
            sh.line(x0, cy + dy * s, x1, cy + dy * s, lw)
    elif kind == "diameter":
        sh.circle(cx, cy, s * 0.5, lw)
        sh.line(cx - s * 0.7, cy - s * 0.7, cx + s * 0.7, cy + s * 0.7, lw)


def fcf(sh, x, y, cells, anchor=None, h=4.8, tsize=5.2, leader_pts=None, attach="left"):
    # cells: list of ('sym',kind,width) or ('text',str,width); draws frame from x,y (bottom-left)
    total = sum(c[2] for c in cells)
    sh.rect(x, y, total, h, 0.3, black, fill=white)
    cx = x
    for typ, val, w in cells:
        if typ == "sym":
            gdt_symbol(sh, cx + w / 2, y + h / 2, val)
        else:
            sh.text(cx + w / 2, y + h / 2 - 0.75, val, tsize, anchor="c")
        cx += w
        if cx < x + total - 1e-6:
            sh.line(cx, y, cx, y + h, 0.25, black)
    if anchor is not None:
        side = (x, y + h / 2) if attach == "left" else (x + total, y + h / 2)
        if leader_pts is None:
            leader_pts = [
                anchor,
                (x - 2 if attach == "left" else x + total + 2, y + h / 2),
                side,
            ]
        leader(sh, leader_pts, "")
    return (x, y, total, h)


def datum(sh, anchor, box_x, box_y, letter, triangle_dir=90, box=5.0, leader_pts=None):
    # filled triangle tip at anchor pointing along triangle_dir (deg), base connected by leader to box center (box_x,box_y)
    a = math.radians(triangle_dir)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx
    tip = anchor
    base_c = (anchor[0] + tx * 2.2, anchor[1] + ty * 2.2)
    p1 = (base_c[0] + nx * 1.2, base_c[1] + ny * 1.2)
    p2 = (base_c[0] - nx * 1.2, base_c[1] - ny * 1.2)
    c = sh.c
    c.saveState()
    c.setFillColor(black)
    c.setStrokeColor(black)
    p = c.beginPath()
    p.moveTo(pt(tip[0]), pt(tip[1]))
    p.lineTo(pt(p1[0]), pt(p1[1]))
    p.lineTo(pt(p2[0]), pt(p2[1]))
    p.close()
    c.drawPath(p, stroke=0, fill=1)
    c.restoreState()
    if leader_pts is None:
        leader_pts = [
            base_c,
            (box_x, box_y - box / 2 if box_y > base_c[1] else box_y + box / 2),
        ]
    else:
        sh.poly([base_c] + leader_pts, False, 0.3)
    sh.rect(box_x - box / 2, box_y - box / 2, box, box, 0.35, black, fill=white)
    sh.text(box_x, box_y - 1.55, letter, 7.5, bold=True, anchor="c")


def title_block(sh, title, dwg, sheetno, scale, material, mass, notes_extra=None):
    # x=225..408, y=12..62
    x0, y0, x1, y1 = 225.0, 12.0, 408.0, 62.0
    sh.rect(x0, y0, x1 - x0, y1 - y0, 0.5, black, fill=white)
    # horizontal lines
    rows = [62, 47, 37, 27, 19, 12]
    for yy in rows[1:-1]:
        sh.line(x0, yy, x1, yy, 0.3)
    # row heights: title 15, then 10,10,8,7
    sh.text(x0 + 2, 58.0, title, 8.8, bold=True)
    sh.text(x0 + 2, 55.5, title if len(title) < 24 else "", 5.5) if False else None
    # row 2: drawing no | rev
    sh.line(330, 47, 330, 62, 0.3)
    sh.text(x0 + 2, 48.5, "DRAWING NO.", 4.5, col=GRAY)
    sh.text(x0 + 2, 44.0, dwg, 8.5, bold=True)
    sh.text(332, 48.5, "REVISION", 4.5, col=GRAY)
    sh.text(332, 44.0, "Rev B2", 8.0, bold=True)
    # row 3: material | mass | scale
    sh.line(322, 37, 322, 47, 0.3)
    sh.line(365, 37, 365, 47, 0.3)
    sh.text(x0 + 2, 42.0, "MATERIAL", 4.2, col=GRAY)
    sh.text(x0 + 2, 38.3, material, 5.6)
    sh.text(324, 42.0, "DRY MASS", 4.2, col=GRAY)
    sh.text(324, 38.3, mass, 6.5, bold=True)
    sh.text(367, 42.0, "SCALE", 4.2, col=GRAY)
    sh.text(367, 38.3, scale, 6.2)
    # row 4: designer | date | sheet
    sh.line(300, 27, 300, 37, 0.3)
    sh.line(355, 27, 355, 37, 0.3)
    sh.text(x0 + 2, 33.0, "DESIGNER", 4.2, col=GRAY)
    sh.text(x0 + 2, 29.0, "Ajeet Krishnasamy", 6.0)
    sh.text(302, 33.0, "DATE", 4.2, col=GRAY)
    sh.text(302, 29.0, "2026-12-17", 6.2)
    sh.text(357, 33.0, "SHEET", 4.2, col=GRAY)
    sh.text(357, 29.0, sheetno, 6.5, bold=True)
    # row 5: status, projection, tolerance
    sh.line(278, 19, 278, 27, 0.3)
    sh.line(345, 19, 345, 27, 0.3)
    sh.text(x0 + 2, 23.0, "DOCUMENT STATUS", 4.2, col=GRAY)
    sh.text(x0 + 2, 19.7, "FOR MFG", 6.8, bold=True)
    sh.text(280, 23.0, "GENERAL TOL.", 4.2, col=GRAY)
    sh.text(280, 19.7, "ISO 2768-mK / ASME Y14.5-2018 / mm", 5.1)
    sh.text(347, 23.0, "UNITS / PROJECTION", 4.2, col=GRAY)
    # third angle symbol
    sh.text(347, 19.1, "mm / 3RD ANGLE", 4.5)
    # truncated cone + circle symbol
    cx, cy = 389.0, 21.5
    sh.circle(cx - 5.0, cy, 2.2, 0.3)
    sh.circle(cx - 5.0, cy, 1.1, 0.25)
    sh.poly(
        [
            (cx + 1.8, cy - 1.3),
            (cx + 6.0, cy - 2.2),
            (cx + 6.0, cy + 2.2),
            (cx + 1.8, cy + 1.3),
        ],
        True,
        0.3,
    )
    sh.line(cx - 9.0, cy, cx + 9.0, cy, 0.2, black, dash=[2.0, 0.8, 0.5, 0.8])
    # row 6: approved/status note
    sh.line(300, 12, 300, 19, 0.3)
    sh.text(x0 + 2, 15.5, "APPROVED BY", 4.2, col=GRAY)
    sh.text(x0 + 2, 12.8, "N/A (FOR REVIEW)", 5.2)
    sh.text(302, 15.5, "STANDARD", 4.2, col=GRAY)
    sh.text(302, 12.8, "ASME Y14.5-2018 / ISO 2768-mK", 5.2)


def border(sh):
    sh.rect(8, 8, 404, 281, 0.7, black)
    sh.rect(10, 10, 400, 277, 0.35, black)
    # simple zone marks optional
    for i in range(1, 8):
        x = 10 + 400 * i / 8
        sh.line(x, 8, x, 10, 0.2, GRAY)
        sh.line(x, 287, x, 289, 0.2, GRAY)
        sh.text(x, 7.0, str(i + 1), 4.5, anchor="c", col=GRAY)
    for j, L in enumerate("ABCDEF"):
        y = 10 + 277 * (j + 0.5) / 6
        sh.text(6.8, y - 0.8, L, 5, anchor="c", col=GRAY)
        sh.text(413.2, y - 0.8, L, 5, anchor="c", col=GRAY)


def notes_block(sh, x, y, w, title, items, tsize=5.2, lead=2.9, bold_title=True):
    sh.text(x, y, title, tsize + 0.8, bold=bold_title)
    yy = y - lead * 1.4
    for idx, it in enumerate(items, 1):
        # wrap text roughly at chars
        maxc = max(20, int(w / (tsize * 0.42)))  # mm per char approx
        words = it.split()
        lines = []
        cur = ""
        prefix = f"{idx}. " if len(items) > 1 else ""
        for w0 in words:
            test = (cur + " " + w0).strip()
            if len(test) + len(prefix) > maxc and cur:
                lines.append(cur)
                cur = w0
            else:
                cur = test
        if cur:
            lines.append(cur)
        for li, ln in enumerate(lines):
            sh.text(
                x if li == 0 else x + 4.0, yy, (prefix + ln) if li == 0 else ln, tsize
            )
            yy -= lead
        yy -= 0.25
    return yy


# ---------------- geometry transforms ----------------
def transform(pts, sx, sy, ox, oy, s=1.0, swap=False, flipx=False, flipy=False):
    # pts world 2D; if swap -> screen x from world y, screen y from world x
    out = []
    for a, b in pts:
        if swap:
            u, v = b, a
        else:
            u, v = a, b
        if flipx:
            u = -u
        if flipy:
            v = -v
        out.append((ox + sx + s * u, oy + sy + s * v))
    return out


# ====================== SHEET 1 ======================
def sheet1(path):
    sh = Sheet(path)
    border(sh)
    c = sh.c
    # ---- title block ----
    title_block(
        sh,
        "GT SWAN-NECK REAR WING ASSEMBLY",
        "RW-101-ASSY",
        "1 OF 3",
        "AS SHOWN (1:12 / 1:4)",
        "CFRP 1550 kg/m3 + 7075-T6 AL 2810 kg/m3",
        "14.628 kg",
    )
    # ---- Notes block lower left ----
    notes = [
        "INTERPRET DIMENSIONS AND TOLERANCES PER ASME Y14.5-2018. ALL DIMENSIONS IN MM.",
        "MAINPLANE AND ENDPLATES: AUTOCLAVE-CURED CFRP COMPOSITE WITH INTERNAL FOAM/HONEYCOMB CORE AND LOCAL HARDPOINTS AT CLEVIS AND TIP INTERFACES.",
        "BOND/BOLT UPPER CLEVIS MOUNTS TO MAINPLANE HARDPOINTS WITH STRUCTURAL EPOXY + FLUSH HARDWARE; TORQUE SHEAR BOLTS WITH NYLON-INSERT LOCKNUTS.",
        "VERIFY SYMMETRIC ANGLE OF ATTACK (AOA) WITHIN ±0.25° ACROSS LEFT AND RIGHT CLEVIS STATIONS AFTER ASSEMBLY.",
        "BOM MAINPLANE MASS REFLECTS SOLID CAD VOLUME AT 1550 KG/M^3 FOR FEA/FSI STEP TRACEABILITY; AUTOCLAVE HOLLOW FOAM-CORE FLIGHT BUILD ESTIMATED AT ~3.1 KG MAINPLANE (~6.3 KG TOTAL ASSY).",
    ]
    ny = notes_block(
        sh, 14, 35.6, 206, "GENERAL ASSEMBLY NOTES:", notes, tsize=4.15, lead=1.82
    )
    sh.text(
        14,
        ny - 0.4,
        "ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018.",
        4.4,
        col=GRAY,
    )

    # ---- right column tables ----
    # BOM
    bx, by, bw = 225.0, 62.5, 183.0
    rows = [
        ("ITEM", "PART NAME", "QTY", "MATERIAL", "UNIT MASS (g)"),
        ("1", "MAINPLANE (wing_main)", "1", "CFRP", "11380.5"),
        ("2", "ENDPLATES (left/right)", "2", "CFRP", "281.9"),
        ("3", "SWAN-NECK UPRIGHTS (L/R)", "2", "7075-T6 AL", "1210.7"),
        ("4", "UPPER CLEVIS MOUNTS (L/R)", "2", "7075-T6 AL", "131.4"),
        ("5", "GURNEY FLAP (INTEGRAL TO ITEM 1)", "1", "CFRP", "INCL. ITEM 1"),
        ("REF", "CLEVIS SHEAR BOLTS + BASE BOLTS (NOT MODELED)", "REF", "STEEL", "REF"),
    ]
    colw = [10, 70, 10, 28, 65]
    rh = 4.6
    sh.text(
        bx,
        by + rh * len(rows) + 2.6,
        "BILL OF MATERIALS (V4 HIGH-LOAD CONFIGURATION)",
        5.6,
        bold=True,
    )
    ytop = by + rh * len(rows)
    for ri, row in enumerate(rows):
        yy = ytop - (ri + 1) * rh
        if ri == 0:
            sh.rect(bx, yy, bw, rh, 0.3, black, fill=Color(0.92, 0.92, 0.92))
        else:
            sh.rect(bx, yy, bw, rh, 0.2, black)
        xx = bx
        for ci, (val, w) in enumerate(zip(row, colw)):
            if ci == 0:
                sh.text(xx + 1.0, yy + 1.4, str(val), 5.0, bold=(ri == 0))
            elif ci == 4:
                sh.text(
                    xx + w - 1.0, yy + 1.4, str(val), 5.0, anchor="r", bold=(ri == 0)
                )
            else:
                sh.text(xx + 1.0, yy + 1.4, str(val), 4.9, bold=(ri == 0))
            if ci < len(colw) - 1:
                sh.line(xx + colw[ci], yy, xx + colw[ci], yy + rh, 0.2)
            xx += w
    # variant table
    vx, vy, vw = 225.0, by + rh * len(rows) + 11.0, 183.0
    vrows = [
        (
            "VARIANT",
            "SPAN (mm)",
            "ROOT/TIP CHORD (mm)",
            "PYLON STANCE (mm)",
            "GURNEY (mm)",
            "DRY MASS (kg)",
        ),
        ("V1 SWEPT BASELINE", "1400", "260 / 230", "680", "0", "14.701"),
        ("V2 STRAIGHT TRACK", "1400", "260 / 260", "680", "0", "15.615"),
        ("V3 WIDE STANCE", "1400", "260 / 230", "980", "0", "14.681"),
        ("V4 HIGH-LOAD GURNEY", "1400", "260 / 230", "680", "12", "14.628"),
    ]
    vc = [43, 22, 38, 29, 22, 29]
    vrh = 4.4
    sh.text(
        vx,
        vy + vrh * len(vrows) + 2.6,
        "4-VARIANT CONFIGURATION TABLE (EXACT CAD VALUES)",
        5.6,
        bold=True,
    )
    vytop = vy + vrh * len(vrows)
    for ri, row in enumerate(vrows):
        yy = vytop - (ri + 1) * vrh
        if ri == 0:
            sh.rect(vx, yy, vw, vrh, 0.3, black, fill=Color(0.92, 0.92, 0.92))
        else:
            sh.rect(vx, yy, vw, vrh, 0.2, black)
        xx = vx
        for ci, (val, w) in enumerate(zip(row, vc)):
            sz = 4.7 if ri == 0 else 4.5
            if ci == 0:
                sh.text(xx + 1.0, yy + 1.3, str(val), sz, bold=(ri == 0), anchor="l")
            else:
                sh.text(xx + w / 2, yy + 1.3, str(val), sz, bold=(ri == 0), anchor="c")
            if ci < len(vc) - 1:
                sh.line(xx + vc[ci], yy, xx + vc[ci], yy + vrh, 0.2)
            xx += w
    iso_rect = (298.0, 152.0, 110.0, 122.0)  # placeholder for iso vector overlay
    sh.text(
        iso_rect[0] + iso_rect[2] / 2,
        iso_rect[1] - 4.0,
        "ISOMETRIC REFERENCE VIEW (HIDDEN LINES REMOVED)",
        5.2,
        anchor="c",
    )

    # ============ TOP VIEW ============
    s = 1 / 12.0
    cx, cy = 105.0, 235.0
    xmid = 74.2

    def top_pt(X, Y):
        return (cx + s * Y, cy + s * (X - xmid))

    # wing planform polygon
    plan = GEOM["wing_planform"]
    le_pts = []
    te_pts = []
    # plan list y increasing; create polygon around: LE from left to right? x values: le=min x, te=max x
    for Y, xmin, xmax in plan:
        le_pts.append(top_pt(xmin, Y))
        te_pts.append(top_pt(xmax, Y))
    poly = le_pts + te_pts[::-1]
    sh.poly(poly, True, 0.45, black, fill=Color(0.93, 0.93, 0.95))
    # centerline of wing span
    centerline(sh, cx, cy + s * (-20 - xmid), cx, cy + s * (340 - xmid))
    # endplates rectangles
    ep = GEOM["endplate_side"][0]["pts"]
    xs = [p[0] for p in ep]
    xmin_e, xmax_e = min(xs), max(xs)
    for sign in (-1, 1):
        if sign < 0:
            y0, y1 = -705.0, -700.0
        else:
            y0, y1 = 700.0, 705.0
        p1 = top_pt(xmin_e, y0)
        p2 = top_pt(xmax_e, y0)
        p3 = top_pt(xmax_e, y1)
        p4 = top_pt(xmin_e, y1)
        sh.poly([p1, p2, p3, p4], True, 0.4, black, fill=Color(0.82, 0.82, 0.84))
    # uprights & footplates from bottom slice (left side and mirrored right)
    foot_loops = GEOM["upright_bottom"]
    outer = np.array(foot_loops[0]["pts"])  # (x,y)
    for sign in (-1, 1):
        # footplate outline and holes, mirrored for right side around Y=0
        pts = [top_pt(x, sign * y) for x, y in outer]
        sh.poly(pts, True, 0.35, black, fill=Color(0.88, 0.88, 0.90))
        for l in foot_loops[1:]:
            hp = np.array(l["pts"])
            ctr = hp.mean(0)
            # draw hole circle
            pp = top_pt(ctr[0], sign * ctr[1])
            sh.circle(pp[0], pp[1], 4.25 * s, 0.3, black, fill=white)
        # blade footprint rectangle x -176..145.3, y sign*(334..346)
        y0, y1 = (334.0, 346.0) if sign > 0 else (-346.0, -334.0)
        A = top_pt(-176.0, y0)
        B = top_pt(145.3, y0)
        C = top_pt(145.3, y1)
        D = top_pt(-176.0, y1)
        sh.poly([A, B, C, D], True, 0.35, black, fill=Color(0.80, 0.80, 0.83))
        # clevis footprint x 46.17..140.22 y sign*(323..357), slot lines
        if sign < 0:
            yy0, yy1 = -357.0, -323.0
        else:
            yy0, yy1 = 323.0, 357.0
        e1 = top_pt(46.17, yy0)
        e2 = top_pt(140.22, yy0)
        e3 = top_pt(140.22, yy1)
        e4 = top_pt(46.17, yy1)
        sh.poly([e1, e2, e3, e4], True, 0.3, black)
        # slot gap lines at y=+-6.25 around center
        for sy in (-6.25, 6.25):
            Ya = top_pt(46.17, sign * 340.0 + sy)
            Yb = top_pt(140.22, sign * 340.0 + sy)
            sh.line(Ya[0], Ya[1], Yb[0], Yb[1], 0.25, black)
        # bevel break lines approx x 66.76 & 123.39 spanning cheek width? draw light
    # Cutting plane A-A through left upright centerline Y=-340
    xcut = cx + s * (-340.0)
    sh.line(xcut, 212.0, xcut, 264.5, 0.55, black, dash=[5.0, 1.2, 0.8, 1.2])
    sh.arrow(xcut, 264.3, 0, size=3.0, halfw=1.0)
    sh.arrow(xcut, 212.2, 0, size=3.0, halfw=1.0)
    sh.text(xcut - 3.8, 264.2, "A", 8.5, bold=True, anchor="c")
    sh.text(xcut - 3.8, 212.2, "A", 8.5, bold=True, anchor="c")
    # Top view dimensions
    ytop = cy + s * (xmax_e - xmid)  # endplate top y
    dim_h(
        sh,
        cx + s * (-705),
        cx + s * 705,
        273.5,
        "1400",
        from1=ytop,
        from2=ytop,
        tsize=6.0,
        dy=0.9,
        gap=0.8,
    )
    # root chord vertical dim at x=34
    y_le = top_pt(0.0, 0)[1]
    y_te = top_pt(254.11, 0)[1]
    dim_v(
        sh, y_le, y_te, 33.0, "260 (254.1 PROJ)", from1=cx, from2=cx, tsize=5.2, dx=0.9
    )
    # endplate length vertical at x=21
    y_ep1 = top_pt(xmin_e, -700)[1]
    y_ep2 = top_pt(xmax_e, -700)[1]
    dim_v(
        sh,
        y_ep1,
        y_ep2,
        21.5,
        "340 (323.5 PROJ)",
        from1=cx + s * (-705),
        from2=cx + s * (-705),
        tsize=5.0,
        dx=0.9,
    )
    # tip chord vertical at x=194
    xtip = cx + s * 700.0
    yt_le = top_pt(35.0, 700)[1]
    yt_te = top_pt(35.0 + 224.75, 700)[1]
    dim_v(
        sh,
        yt_le,
        yt_te,
        194.0,
        "230 (224.8 PROJ)",
        from1=xtip,
        from2=xtip,
        tsize=5.0,
        dx=0.9,
    )
    # LE sweep offset at x=207
    dim_v(sh, y_le, yt_le, 207.0, "", from1=cx, from2=xtip, tsize=5.0, side="out")
    sh.text(208.9, (y_le + yt_le) / 2, "35 LE SWEEP (2.86°)", 5.0, angle=90, anchor="c")
    # stance dim below
    dim_h(
        sh,
        cx + s * (-340),
        cx + s * 340,
        204.2,
        "680",
        from1=top_pt(-20.0, -340)[1],
        from2=top_pt(-20.0, 340)[1],
        tsize=5.8,
        dy=0.9,
    )
    # endplate thickness leader
    leader(
        sh,
        [
            (cx + s * 703, cy + s * (300 - xmid)),
            (cx + s * 703 + 6, 258.0),
            (cx + s * 703 + 10, 258.0),
        ],
        "2X ENDPLATE 5.0 THK",
        tsize=4.9,
    )
    # view title
    sh.text(105, 196.5, "TOP VIEW  SCALE 1:12", 6.4, bold=True, anchor="c")

    # ============ FRONT VIEW ============
    s = 1 / 12.0
    cx = 105.0
    ybase = 152.0

    def front_pt(Y, Z):
        return (cx + s * Y, ybase + s * Z)

    # wing front silhouette polygon from envelope bins
    env = GEOM["wing_front"]
    lo = [front_pt(y, zmin) for y, zmin, zmax in env]
    hi = [front_pt(y, zmax) for y, zmin, zmax in env]
    sh.poly(lo + hi[::-1], True, 0.45, black, fill=Color(0.93, 0.93, 0.95))
    # endplates
    for sign in (-1, 1):
        Y0, Y1 = (700, 705) if sign > 0 else (-705, -700)
        p = [
            front_pt(Y0, 166.43),
            front_pt(Y1, 166.43),
            front_pt(Y1, 318.8),
            front_pt(Y0, 318.8),
        ]
        sh.poly(p, True, 0.4, black, fill=Color(0.82, 0.82, 0.84))
    # uprights, feet, clevises front projections
    for yc in (-340.0, 340.0):
        # footplate
        p = [
            front_pt(yc - 27, 0),
            front_pt(yc + 27, 0),
            front_pt(yc + 27, 14),
            front_pt(yc - 27, 14),
        ]
        sh.poly(p, True, 0.35, black, fill=Color(0.88, 0.88, 0.90))
        # blade
        p = [
            front_pt(yc - 6, 14),
            front_pt(yc + 6, 14),
            front_pt(yc + 6, 291.16),
            front_pt(yc - 6, 291.16),
        ]
        sh.poly(p, True, 0.35, black, fill=Color(0.84, 0.84, 0.87))
        # clevis width34
        p = [
            front_pt(yc - 17, 252.16),
            front_pt(yc + 17, 252.16),
            front_pt(yc + 17, 290.24),
            front_pt(yc - 17, 290.24),
        ]
        sh.poly(p, True, 0.3, black)
    # centerline vertical
    centerline(sh, cx, ybase - 3, cx, ybase + s * 330)
    # dimensions
    dim_v(
        sh,
        ybase,
        ybase + s * 318.8,
        30.0,
        "318.8 OVERALL HEIGHT",
        from1=cx + s * (-705),
        from2=cx + s * (-705),
        tsize=5.1,
        dx=0.9,
    )
    dim_v(
        sh,
        ybase + s * 166.43,
        ybase + s * 318.8,
        191.0,
        "152.4 ENDPLATE",
        from1=cx + s * 705,
        from2=cx + s * 705,
        tsize=5.0,
        dx=0.9,
    )
    dim_v(
        sh,
        ybase,
        ybase + s * 224.77,
        201.5,
        "224.8 WING CLEARANCE",
        from1=cx,
        from2=cx,
        tsize=5.0,
        dx=0.9,
    )
    dim_h(
        sh,
        cx + s * (-340),
        cx + s * 340,
        144.2,
        "680",
        from1=ybase,
        from2=ybase,
        tsize=5.6,
        dy=0.9,
    )
    sh.text(105, 138.3, "FRONT VIEW  SCALE 1:12", 6.4, bold=True, anchor="c")

    # ============ SECTION A-A ============
    s = 0.25
    x0w = -184.05
    px0 = 22.0
    py0 = 48.0

    def sec_pt(X, Z):
        return (px0 + s * (X - x0w), py0 + s * Z)

    # far endplate outline behind (thin)
    ep = GEOM["endplate_side"][0]["pts"]
    sh.poly([sec_pt(x, z) for x, z in ep], True, 0.25, GRAY)
    # clevis far cheek outline behind (thin)
    cl = GEOM["clevis_side"][0]["pts"]
    sh.poly([sec_pt(x, z) for x, z in cl], True, 0.25, GRAY)
    for l in GEOM["clevis_side"][1:]:
        sh.poly([sec_pt(x, z) for x, z in l["pts"]], True, 0.22, GRAY)
    # wing section cut + hatch
    wing = [np.array(l["pts"]) for l in GEOM["wing_sec"]]
    wing_pg = [np.array([sec_pt(x, z) for x, z in l]) for l in wing]
    for l in wing_pg:
        sh.poly([tuple(p) for p in l], True, 0.5, black)
    draw_hatch(sh, wing_pg, spacing=1.25, angle=45, col=GRAY, w=0.18)
    # upright cut section + hatch
    up = [np.array(l["pts"]) for l in GEOM["upright_side"]]
    up_pg = [np.array([sec_pt(x, z) for x, z in l]) for l in up]
    for l in up_pg:
        sh.poly([tuple(p) for p in l], True, 0.5, black)
    # hatch main outer loop with even-odd holes (pockets etc)
    draw_hatch(sh, up_pg, spacing=1.25, angle=-45, col=GRAY, w=0.18)
    # centerlines
    centerline(sh, *sec_pt(8.257, 240), *sec_pt(8.257 + 30, 240), w=0.2)
    # dimensions
    # gurney height: find top gurney from wing polygon near x max
    wp = wing[0]
    top_idx = np.argmax(wp[:, 1])
    top_pt_w = wp[top_idx]
    # gurney base: find wing upper point near top x range excluding very narrow max region
    cand = wp[(wp[:, 1] > top_pt_w[1] - 14) & (wp[:, 0] < top_pt_w[0] - 0.5)]
    g_base_z = (
        float(np.percentile(cand[:, 1], 99)) if len(cand) else float(top_pt_w[1] - 12)
    )
    # use exact 12.0 nominal measured at trailing edge: locate base as TE top near x
    # find point on upper wing surface near TE: max z among points with x < top_pt_w[0]-2
    # V4 integral Gurney is exactly 12.0 mm above the wing trailing-edge top surface
    g_base_z = float(top_pt_w[1]) - 12.0
    hactual = float(top_pt_w[1] - g_base_z)
    pgx, pg_top = sec_pt(top_pt_w[0], top_pt_w[1])
    _, pg_base = sec_pt(top_pt_w[0], g_base_z)
    dim_v(
        sh,
        pg_base,
        pg_top,
        158.0,
        "12 GURNEY",
        from1=pgx,
        from2=pgx,
        tsize=5.0,
        dx=0.9,
        side="out",
    )
    # footplate height at left front
    pf1 = sec_pt(-184.05, 0)
    pf2 = sec_pt(-184.05, 14)
    dim_v(
        sh,
        pf1[1],
        pf2[1],
        px0 - 7.5,
        "14.0 FOOT",
        from1=pf1[0],
        from2=pf1[0],
        tsize=5.0,
        dx=-0.9,
        side="out",
        anchor="c",
    )
    # arch throat clearance radial at 65 deg (from earlier LE clearance calc), center C (8.257,240), r=22.782
    C = (8.257, 240.0)
    r = 22.782
    ang = math.radians(65.0)
    rho_w = 4.79
    pw = (C[0] + rho_w * math.cos(ang), C[1] + rho_w * math.sin(ang))
    pt_ = (C[0] + r * math.cos(ang), C[1] + r * math.sin(ang))
    p1 = sec_pt(*pw)
    p2 = sec_pt(*pt_)
    sh.line(p1[0], p1[1], p2[0], p2[1], 0.25, black)
    sh.arrow(p1[0], p1[1], math.degrees(ang) + 180, size=1.5, halfw=0.45)
    sh.arrow(p2[0], p2[1], math.degrees(ang), size=1.5, halfw=0.45)
    mid = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
    leader(
        sh,
        [mid, (112.0, 85.0), (140.0, 85.0)],
        "18.0 MIN THROAT TO LE",
        tsize=4.8,
        align="l",
    )
    # clevis location chain dims above wing
    x_le = 8.257
    x_cl = 46.17
    x_b1 = 80.052
    x_b2 = 107.225
    y_dim = 130.8
    # extension to top features
    for xw in (x_le, x_cl, x_b1):
        p = sec_pt(xw, 305.0 if xw == x_le else 292.0)
        sh.line(p[0], p[1], p[0], y_dim + 1.2, 0.22, GRAY)
    sh.line(
        *sec_pt(x_le, 305.0)[:1], y_dim, *sec_pt(x_b1, 305.0)[:1], y_dim, 0.0, black
    ) if False else None
    xa = sec_pt(x_le, 0)[0]
    xb = sec_pt(x_cl, 0)[0]
    xc = sec_pt(x_b1, 0)[0]
    sh.line(xa, y_dim, xc, y_dim, 0.25, black)
    sh.arrow(xa, y_dim, 0)
    sh.arrow(xb, y_dim, 180)
    sh.arrow(xb, y_dim, 0)
    sh.arrow(xc, y_dim, 180)
    sh.text((xa + xb) / 2, y_dim + 1.0, f"{(x_cl - x_le):.1f}", 5.0, anchor="c")
    sh.text((xb + xc) / 2, y_dim + 1.0, f"{(x_b1 - x_cl):.1f}", 5.0, anchor="c")
    sh.text(
        (xa + xc) / 2,
        y_dim + 4.8,
        "LE TO CLEVIS / FRONT BOLT",
        4.3,
        anchor="c",
        col=GRAY,
    )

    # item balloons 1..5
    def balloon(num, bx_, by_, anchor_w, label):
        p = sec_pt(*anchor_w)
        # leader from anchor to balloon circumference
        dx = bx_ - p[0]
        dy = by_ - p[1]
        L = math.hypot(dx, dy)
        ex = bx_ - 3.4 * dx / L
        ey = by_ - 3.4 * dy / L
        sh.line(p[0], p[1], ex, ey, 0.25, black)
        sh.arrow(
            p[0],
            p[1],
            math.degrees(math.atan2(p[1] - ey, p[0] - ex)),
            size=1.6,
            halfw=0.45,
        )
        sh.circle(bx_, by_, 3.4, 0.35, black, fill=white)
        sh.text(bx_, by_ - 1.15, str(num), 6.8, bold=True, anchor="c")

    balloon(1, 141.0, 133.0, (150, 294), "")
    balloon(5, 142.0, 109.0, (250, 300), "")
    balloon(2, 172.0, 138.0, (300, 300), "")
    balloon(4, 163.0, 95.0, (110, 280), "")
    balloon(3, 16.5, 84.0, (-70, 180), "")
    # section title
    sh.text(62, 40.0, "SECTION A-A  SCALE 1:4  (Y = -340)", 6.2, bold=True, anchor="c")

    # ---- save reportlab pdf, then overlay vector iso from SolidCraft drawing PDF ----
    sh.save()
    return iso_rect


def overlay_iso(pdf_path, iso_pdf, clip_pts, rect_mm):
    doc = pymupdf.open(pdf_path)
    src = pymupdf.open(iso_pdf)
    page = doc[0]
    x, y, w, h = rect_mm
    target = pymupdf.Rect(
        x * 72 / 25.4,
        (PH - (y + h)) * 72 / 25.4,
        (x + w) * 72 / 25.4,
        (PH - y) * 72 / 25.4,
    )
    clip = pymupdf.Rect(*clip_pts)
    page.show_pdf_page(target, src, 0, clip=clip)
    tmp = pdf_path + ".tmp"
    doc.save(tmp, garbage=4, deflate=True)
    doc.close()
    src.close()
    os.replace(tmp, pdf_path)


def export_png(pdf_path, png_path, dpi=300):
    doc = pymupdf.open(pdf_path)
    pix = doc[0].get_pixmap(dpi=dpi)
    pix.save(png_path)
    doc.close()


# ====================== SHEET 2 ======================
def sheet2(path):
    sh = Sheet(path)
    border(sh)
    title_block(
        sh,
        "SWAN-NECK UPRIGHT",
        "RW-101-001",
        "2 OF 3",
        "AS SHOWN (1:2.5 / 1:2 / 2:1)",
        "7075-T6 ALUMINUM ALLOY (2810 kg/m3)",
        "1.211 kg",
    )
    notes = [
        "GENERAL TOLERANCE ISO 2768-mK. ALL DIMENSIONS IN MM.",
        "SURFACE FINISH Ra 1.6 µm ON DATUM A, CLEVIS TONGUE FACES, AND SHEAR-BOLT BORES; Ra 3.2 µm ELSEWHERE.",
        "BREAK SHARP EDGES 0.5 mm MAX.",
        "HARD BLACK ANODIZE PER MIL-A-8625 TYPE III. MASK SHEAR-BOLT BORES IF REAMED FIT.",
    ]
    ny = notes_block(
        sh, 229, 128.0, 178, "MANUFACTURING NOTES:", notes, tsize=4.75, lead=2.3
    )
    sh.text(
        229,
        ny - 0.5,
        "ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018.",
        4.1,
        col=GRAY,
    )
    # ---- Side Profile View XZ scale 1:2.5 ----
    s = 0.4
    xw0 = -184.05
    px0 = 22.0
    py0 = 150.0

    def side_pt(X, Z):
        return (px0 + s * (X - xw0), py0 + s * Z)

    up_h = GEOM["upright_side"]
    outer = np.array(up_h[0]["pts"])
    for l in up_h:
        pts = [side_pt(X, Z) for X, Z in l["pts"]]
        sh.poly(
            pts,
            True,
            0.45 if l is up_h[0] else 0.35,
            black,
            fill=(white if l is up_h[0] else None),
        )
    xcut = side_pt(-120.0, 0)[0]
    ytopcut = side_pt(0, 291.16)[1] + 6.0
    ybotcut = py0 - 3.0
    sh.line(xcut, ybotcut, xcut, ytopcut, 0.55, black, dash=[5.0, 1.2, 0.8, 1.2])
    sh.arrow(xcut, ytopcut - 0.2, 0, size=3.0, halfw=1.0)
    sh.arrow(xcut, ybotcut + 0.2, 0, size=3.0, halfw=1.0)
    sh.text(xcut - 5.0, ytopcut - 0.4, "B", 8.0, bold=True, anchor="c")
    sh.text(xcut - 5.0, ybotcut - 0.3, "B", 8.0, bold=True, anchor="c")
    dc = side_pt(108.0, 270.0)
    dr = 18.0
    sh.circle(dc[0], dc[1], dr, 0.3, black, dash=[3.0, 1.2])
    sh.text(dc[0] + dr * 0.72, dc[1] + dr * 0.72, "C", 7.0, bold=True)
    ybase = py0
    ytop = side_pt(0, 291.16)[1]
    xrear = side_pt(-20.0, 0)[0]
    xtip = side_pt(145.31, 0)[0]
    xfront = side_pt(-184.05, 0)[0]
    dim_v(
        sh,
        ybase,
        ytop,
        166.0,
        "291.2 OVERALL HEIGHT",
        from1=xrear,
        from2=side_pt(145.31, 291.16)[1],
        tsize=5.0,
        dx=0.9,
    )
    dim_h(
        sh,
        xfront,
        xrear,
        141.0,
        "164.1 FOOT LENGTH",
        from1=ybase,
        from2=ybase,
        tsize=5.0,
        dy=0.9,
    )
    dim_h(
        sh,
        xrear,
        xtip,
        137.5,
        "165.3 REACH TO TONGUE",
        from1=ybase,
        from2=side_pt(145.31, 271.5)[1],
        tsize=4.9,
        dy=0.9,
    )
    dim_h(
        sh,
        xfront,
        xtip,
        132.5,
        "(329.4) OVERALL LENGTH (164.1 + 165.3 = 329.4)",
        from1=ybase,
        from2=side_pt(145.31, 291.16)[1],
        tsize=4.9,
        dy=0.9,
    )
    dim_v(
        sh,
        ybase,
        side_pt(0, 14)[1],
        xfront - 5.0,
        "14.0 FOOT THK",
        from1=xfront,
        from2=xfront,
        tsize=4.6,
        dx=-0.9,
        side="out",
        anchor="c",
    )
    sel = outer[outer[:, 0] > 143.0]
    zmin_tip = float(sel[:, 1].min())
    zmax_tip = float(sel[:, 1].max())
    p1t = side_pt(145.31, zmin_tip)
    p2t = side_pt(145.31, zmax_tip)
    dim_v(
        sh,
        p1t[1],
        p2t[1],
        157.0,
        f"{zmax_tip - zmin_tip:.1f} TONGUE TIP H",
        from1=xtip,
        from2=xtip,
        tsize=4.2,
        dx=0.9,
        side="out",
    )
    b1 = side_pt(80.052, 270.54)
    b2 = side_pt(107.225, 274.761)
    sh.circle(b1[0], b1[1], 3.25 * s, 0.3, black)
    sh.circle(b2[0], b2[1], 3.25 * s, 0.3, black)
    for bx, by in (b1, b2):
        sh.line(bx - 2.2, by, bx + 2.2, by, 0.18, GRAY)
        sh.line(bx, by - 2.2, bx, by + 2.2, 0.18, GRAY)
    leader(
        sh,
        [b1, (101.5, 234.0)],
        "2X Ø8.00 H7 (+0.015/-0.000) REAMED THRU",
        tsize=4.2,
        align="l",
    )
    pockets = [l for l in up_h[1:] if l["area"] > 1000]
    pockets = sorted(pockets, key=lambda l: np.mean(np.array(l["pts"])[:, 1]))
    for idx, l in enumerate(pockets):
        pts = np.array(l["pts"])
        xmin, zmin = pts.min(0)
        xmax, zmax = pts.max(0)
        a = side_pt(xmin, zmin)
        b = side_pt(xmax, zmax)
        sh.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], 0.2, GRAY)
        label = f"{'LOWER' if idx == 0 else 'UPPER'} POCKET {xmax - xmin:.1f} x {zmax - zmin:.1f} ENV, 3X R6.0"
        if idx == 0:
            leader(
                sh,
                [(b[0], b[1]), (b[0] + 7, b[1] + 3), (b[0] + 11, b[1] + 3)],
                label,
                tsize=4.2,
            )
        else:
            leader(
                sh,
                [(b[0], b[1]), (b[0] + 7, b[1] - 4), (b[0] + 11, b[1] - 4)],
                label,
                tsize=4.2,
            )
    sh.text(
        88, 122.5, "SIDE PROFILE VIEW (XZ)  SCALE 1:2.5", 6.1, bold=True, anchor="c"
    )
    # ---- Bottom View (Base Footplate Face Z=0) scale 1:2 ----
    s = 0.5
    px0b = 25.0
    py0b = 76.0

    def bot_pt(X, Y):
        return (px0b + s * (X + 184.05), py0b + s * (Y + 367.0))

    bl = GEOM["upright_bottom"]
    for i, l in enumerate(bl):
        pts = [bot_pt(X, Y) for X, Y in l["pts"]]
        sh.poly(
            pts, True, 0.45 if i == 0 else 0.32, black, fill=(white if i == 0 else None)
        )
    c0 = bot_pt(-105, -340)
    centerline(sh, bot_pt(-184.05, -340)[0] - 2, c0[1], bot_pt(-20, -340)[0] + 2, c0[1])

    def box_dim_h(x1, x2, y, text, from1, from2, tsize=4.8):
        dim_h(sh, x1, x2, y, text, from1=from1, from2=from2, tsize=tsize, dy=0.9)
        xc = (x1 + x2) / 2
        tw = len(text) * tsize * 0.35
        sh.rect(xc - tw / 2 - 0.7, y + 0.7, tw + 1.4, tsize * 0.42, 0.2, black)

    def box_dim_v(y1, y2, x, text, from1, from2, tsize=4.8, dx=0.9, side="in"):
        dim_v(
            sh, y1, y2, x, text, from1=from1, from2=from2, tsize=tsize, dx=dx, side=side
        )
        yc = (y1 + y2) / 2
        size_mm = tsize * 0.3528
        tw = sh.c.stringWidth(text, "Helvetica", tsize) * 0.3528
        if dx >= 0:
            xb = x + max(abs(dx), 0.80 * size_mm + 0.45)
        else:
            xb = x - max(abs(dx), 0.25 * size_mm + 0.45)
        sh.rect(
            xb - 0.82 * size_mm - 0.35,
            yc - tw / 2 - 0.45,
            1.10 * size_mm + 0.7,
            tw + 0.9,
            0.2,
            black,
        )

    xL = bot_pt(-184.05, 0)[0]
    xR = bot_pt(-20, 0)[0]
    dim_h(
        sh,
        xL,
        xR,
        111.5,
        "164.1 OVERALL LENGTH",
        from1=bot_pt(-184.05, -340)[1],
        from2=bot_pt(-20, -340)[1],
        tsize=5.0,
        dy=0.9,
    )
    yT = bot_pt(0, -313)[1]
    yB = bot_pt(0, -367)[1]
    dim_v(sh, yB, yT, 113.0, "54.0 WIDTH", from1=xR, from2=xR, tsize=5.0, dx=0.9)
    x_rear = bot_pt(-20, -340)[0]
    x_h1 = bot_pt(-120, -340)[0]
    x_h2 = bot_pt(-40, -340)[0]
    y_row1 = bot_pt(-105, -355)[1]
    y_row2 = bot_pt(-105, -325)[1]
    y_center = bot_pt(-105, -340)[1]
    box_dim_h(
        x_rear,
        x_h2,
        69.5,
        "20",
        from1=bot_pt(-20, -360)[1],
        from2=bot_pt(-40, -360)[1],
        tsize=4.8,
    )
    box_dim_h(
        x_h2,
        x_h1,
        69.5,
        "80",
        from1=bot_pt(-40, -360)[1],
        from2=bot_pt(-120, -360)[1],
        tsize=4.8,
    )
    box_dim_v(
        y_row1,
        y_row2,
        121.0,
        "30",
        from1=bot_pt(-40, -355)[0],
        from2=bot_pt(-40, -325)[0],
        tsize=4.8,
        dx=0.9,
    )
    box_dim_v(
        y_center,
        y_row2,
        128.0,
        "15",
        from1=bot_pt(-40, -340)[0],
        from2=bot_pt(-40, -325)[0],
        tsize=4.8,
        dx=0.9,
    )
    leader(
        sh,
        [bot_pt(-178, -334), (14, 110), (14, 115), (16, 115)],
        "35° NOSE TAPER (2X), R8 NOSE",
        tsize=4.0,
        align="l",
    )
    h1 = bot_pt(-120, -355)
    h2 = bot_pt(-40, -355)
    h3 = bot_pt(-120, -325)
    h4 = bot_pt(-40, -325)
    # Overall base hole pattern callout (clarified: 2X datum holes B/C, 2X remaining below)
    ov_anchor = (h4[0], h4[1] + 2.1)
    leader(
        sh,
        [ov_anchor, (h4[0], 104.8), (81.0, 104.8)],
        "",
        tsize=4.0,
        align="l",
    )
    sh.text(
        25.0,
        106.0,
        "4X TOTAL Ø8.50 THRU (M8 CLEARANCE) (2X REMAINING CONTROLLED BELOW)",
        4.0,
    )
    # Datum B flag on h1 and Datum C flag on h2
    datum(
        sh,
        (h1[0] - 1.2, h1[1] + 1.4),
        42.0,
        87.5,
        "B",
        triangle_dir=135,
        leader_pts=[(42.0, 87.5)],
    )
    datum(
        sh,
        (h2[0] + 1.2, h2[1] + 1.4),
        88.0,
        87.5,
        "C",
        triangle_dir=45,
        leader_pts=[(88.0, 87.5)],
    )
    # Perpendicularity Ø0.05 | A attached directly to Datum B hole h1
    fcf(
        sh,
        22.0,
        49.0,
        [("sym", "perpendicularity", 5.0), ("text", "Ø0.05", 10.0), ("text", "A", 5.0)],
        anchor=(h1[0] - 1.0, h1[1] - 1.9),
        h=4.6,
        tsize=4.7,
        leader_pts=[(h1[0] - 1.0, h1[1] - 1.9), (42.0, 53.6)],
    )
    # Position Ø0.10 | A | B attached directly to Datum C hole h2
    fcf(
        sh,
        106.0,
        49.0,
        [
            ("sym", "position", 5.0),
            ("text", "Ø0.10", 10.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
        ],
        anchor=(h2[0] + 2.0, h2[1] - 0.9),
        h=4.6,
        tsize=4.7,
        leader_pts=[(h2[0] + 2.0, h2[1] - 0.9), (109.0, 74.0), (109.0, 53.6)],
    )
    # Remaining 2X holes callout with Position Ø0.20 (M) | A | B | C stacked directly beneath
    rem_anchor = (h3[0] - 0.9, h3[1] - 1.9)
    leader(
        sh,
        [rem_anchor, (47.0, 80.0), (47.0, 64.2), (52.0, 64.2)],
        "",
        tsize=4.0,
        align="l",
    )
    sh.text(53.0, 64.2, "2X Ø8.50 THRU (M8 CLEARANCE)", 4.0)
    sh.text(53.0, 60.8, "(REMAINING 2 HOLES)", 4.0)
    fcf(
        sh,
        53.0,
        53.0,
        [
            ("sym", "position", 5.0),
            ("text", "Ø0.20 (M)", 14.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
            ("text", "C", 4.5),
        ],
        anchor=None,
        h=4.6,
        tsize=4.7,
    )
    sh.text(
        70,
        38.5,
        "BOTTOM VIEW (BASE FOOTPLATE FACE Z = 0)  SCALE 1:2",
        6.0,
        bold=True,
        anchor="c",
    )
    # ---- Section B-B scale 1:2 ----
    ccs = sh.c
    ccs.saveState()
    ccs.translate(pt(0.0), 0)
    s = 0.5
    xsec0 = 152.0
    ysec0 = 48.0

    def secb_pt(Y, Z):
        return (xsec0 + s * (Y + 367.0), ysec0 + s * Z)

    bl = GEOM["upright_secB"]
    loops_pg = [np.array([secb_pt(y, z) for y, z in l["pts"]]) for l in bl]
    for l in loops_pg:
        sh.poly([tuple(p) for p in l], True, 0.45, black, fill=white)
    draw_hatch(sh, loops_pg, spacing=1.1, angle=45, col=GRAY, w=0.18)
    for yy in (-355, -325):
        px = secb_pt(yy, 0)[0]
        centerline(sh, px, ysec0 - 3, px, secb_pt(0, 152.1)[1] + 3, w=0.2)
    dim_h(
        sh,
        secb_pt(-367, 0)[0],
        secb_pt(-313, 0)[0],
        41.5,
        "54.0",
        from1=ysec0,
        from2=ysec0,
        tsize=4.9,
        dy=0.9,
    )
    dim_v(
        sh,
        secb_pt(0, 0)[1],
        secb_pt(0, 14)[1],
        144.0,
        "14.0",
        from1=secb_pt(-367, 14)[0],
        from2=secb_pt(-367, 0)[0],
        tsize=4.5,
        dx=-0.9,
        side="out",
    )
    xbl1 = secb_pt(-346, 0)[0]
    xbl2 = secb_pt(-334, 0)[0]
    dim_h(
        sh,
        xbl1,
        xbl2,
        secb_pt(0, 152.1)[1] + 7.0,
        "12.00 -0.05/-0.15",
        from1=secb_pt(0, 152.1)[1],
        from2=secb_pt(0, 152.1)[1],
        tsize=4.6,
        dy=0.9,
        side="out",
    )
    leader(
        sh,
        [(xbl2 + 0.6, ysec0 + s * 15.0), (186, 63), (190, 63)],
        "R2.0 ROOT FILLET",
        tsize=4.2,
        align="l",
    )
    fcf(
        sh,
        181.0,
        100.0,
        [("sym", "perpendicularity", 5.0), ("text", "0.10", 9.0), ("text", "A", 4.5)],
        anchor=(xbl2, ysec0 + s * 100.0),
        h=4.5,
        tsize=4.5,
        leader_pts=[(xbl2 + 1.5, ysec0 + s * 100.0), (179.8, 102.2)],
    )
    fcf(
        sh,
        181.0,
        92.0,
        [
            ("sym", "position", 5.0),
            ("text", "0.15", 9.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
            ("text", "C", 4.5),
        ],
        anchor=(xbl2, ysec0 + s * 85.0),
        h=4.5,
        tsize=4.5,
        leader_pts=[(xbl2 + 1.5, ysec0 + s * 85.0), (179.8, 94.2)],
    )
    # datum A on flat bottom face of section + flatness 0.05
    a_anchor = (secb_pt(-322, 0)[0], secb_pt(-322, 0)[1])
    datum(sh, a_anchor, 184.0, 49.8, "A", triangle_dir=-90, leader_pts=[(184.0, 49.8)])
    fa = (secb_pt(-332, 0)[0], secb_pt(-332, 0)[1])
    fcf(
        sh,
        194.0,
        47.5,
        [("sym", "flatness", 5.0), ("text", "0.05", 8.0)],
        anchor=fa,
        h=4.4,
        tsize=4.6,
        leader_pts=[fa, (191.0, 49.7)],
    )
    sh.text(162.5, 31.5, "SECTION B-B  SCALE 1:2", 6.0, bold=True, anchor="c")
    ccs.restoreState()
    # ---- Detail C scale 2:1 ----
    d_x0, d_y0, d_w, d_h = 173.0, 158.0, 142.0, 96.0
    wx0 = 75.0
    wz0 = 247.0

    def det_pt(X, Z):
        return (d_x0 + (X - wx0) * 2.0, d_y0 + (Z - wz0) * 2.0)

    cc = sh.c
    cc.saveState()
    p = cc.beginPath()
    p.rect(pt(d_x0), pt(d_y0), pt(d_w), pt(d_h))
    cc.clipPath(p, stroke=0, fill=0)
    for l in up_h:
        pts = [det_pt(X, Z) for X, Z in l["pts"]]
        sh.poly(
            pts,
            True,
            0.55 if l is up_h[0] else 0.45,
            black,
            fill=(white if l is up_h[0] else None),
        )
    b1 = det_pt(80.052, 270.54)
    b2 = det_pt(107.225, 274.761)
    for bx, by in (b1, b2):
        centerline(sh, bx - 4, by, bx + 4, by, w=0.2)
        centerline(sh, bx, by - 4, bx, by + 4, w=0.2)
    cc.restoreState()
    sh.rect(d_x0, d_y0, d_w, d_h, 0.3, black)
    sh.text(d_x0 + 2, d_y0 + d_h - 5.0, "DETAIL C  SCALE 2:1", 6.0, bold=True)
    dim_aligned(sh, b1, b2, 12.0, "27.50", tsize=5.0)
    p_tip = det_pt(145.31, 274.761)
    sh.line(b2[0], b2[1], p_tip[0], p_tip[1], 0.25, GRAY)
    dim_h(
        sh,
        b2[0],
        p_tip[0],
        d_y0 + 8.0,
        "38.1 MIN EDGE (>1.5D)",
        from1=b2[1] - 3.0,
        from2=p_tip[1],
        tsize=4.6,
        dy=0.9,
    )
    # hole callout with position FCF directly beneath; perpendicularity FCF attached to tongue cheek face
    # hole callout text top row, FCFs beneath via leaders; no floating frames
    leader(
        sh,
        [b2, (167.0, 252.0), (167.0, 276.0), (175.0, 276.0)],
        "2X Ø8.00 H7 (+0.015/-0.000) REAMED THRU",
        tsize=4.4,
        align="l",
    )
    fcf(
        sh,
        175.0,
        269.8,
        [
            ("sym", "position", 5.0),
            ("text", "Ø0.10 (M)", 14.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
            ("text", "C", 4.5),
        ],
        anchor=None,
        h=4.5,
        tsize=4.6,
    )
    anc = det_pt(122, 281.5)
    fcf(
        sh,
        214.0,
        269.8,
        [("sym", "parallelism", 5.0), ("text", "Ø0.05", 10.0), ("text", "A", 4.5)],
        anchor=anc,
        h=4.5,
        tsize=4.6,
        leader_pts=[
            (anc[0], anc[1] + 1.5),
            (236.0, 258.0),
            (214.0, 258.0),
            (214.0, 272.0),
        ],
    )
    leader(
        sh,
        [det_pt(132, 286.0), (286.0, 274.0), (258.0, 277.0)],
        "TONGUE THK 12.00 -0.05/-0.15 (SLIP FIT)",
        tsize=4.1,
        align="l",
    )
    iso_rect = (323.0, 179.0, 82.0, 86.0)
    sh.text(
        iso_rect[0] + iso_rect[2] / 2,
        iso_rect[1] - 4.0,
        "ISOMETRIC REFERENCE VIEW",
        5.0,
        anchor="c",
    )
    sh.save()
    return iso_rect


# ====================== SHEET 3 ======================
def sheet3(path):
    sh = Sheet(path)
    border(sh)
    title_block(
        sh,
        "UPPER CLEVIS MOUNT",
        "RW-101-002",
        "3 OF 3",
        "AS SHOWN (1.5:1 / 2:1)",
        "7075-T6 ALUMINUM ALLOY (2810 kg/m3)",
        "0.131 kg",
    )
    notes = [
        "GENERAL TOLERANCE ISO 2768-mK. ALL DIMENSIONS IN MM.",
        "SURFACE FINISH Ra 1.6 µm ON INNER SLOT FACES AND COAXIAL BOLT BORES; Ra 3.2 µm ELSEWHERE.",
        "GRIT-BLAST OR ABRADE BOTTOM CONTOUR PRIOR TO STRUCTURAL BONDING.",
        "HARD BLACK ANODIZE PER MIL-A-8625 TYPE III. MASK BOTTOM BONDING FACE.",
        "SHIM SLOT TO 0.10 MM MAX CLEARANCE AT ASSEMBLY IF NOMINAL 0.25 MM/SIDE CAD CLEARANCE IS RETAINED.",
    ]
    ny = notes_block(
        sh, 230, 140.0, 176, "MANUFACTURING NOTES:", notes, tsize=4.75, lead=2.35
    )
    sh.text(
        230,
        ny - 0.5,
        "ALL PATTERN DIMENSIONS CONTROLLING TRUE POSITION FEATURES ARE BASIC PER ASME Y14.5-2018.",
        4.1,
        col=GRAY,
    )
    # ===== Side View XZ scale 1.5:1 =====
    s = 1.5
    xw0 = 46.17
    zw0 = 252.16
    px0 = 24.0
    py0 = 210.0

    def side_pt(X, Z):
        return (px0 + s * (X - xw0), py0 + s * (Z - zw0))

    cl = GEOM["clevis_side"]
    for i, l in enumerate(cl):
        pts = [side_pt(X, Z) for X, Z in l["pts"]]
        sh.poly(
            pts, True, 0.5 if i == 0 else 0.4, black, fill=(white if i == 0 else None)
        )
    # centerline through bolt axes
    b1 = side_pt(80.052, 270.54)
    b2 = side_pt(107.225, 274.761)
    for bx, by in (b1, b2):
        centerline(sh, bx - 8, by, bx + 8, by, w=0.2)
        centerline(sh, bx, by - 8, bx, by + 8, w=0.2)
    # cutting plane D-D through front bolt axis X=80.052
    xcut = side_pt(80.052, 0)[0]
    sh.line(
        xcut,
        py0 - 4.0,
        xcut,
        py0 + s * (290.24 - zw0) + 6.0,
        0.55,
        black,
        dash=[5.0, 1.2, 0.8, 1.2],
    )
    sh.arrow(xcut + 0.2, py0 - 3.8, 90, size=3.0, halfw=1.0)
    sh.arrow(xcut + 0.2, py0 + s * (290.24 - zw0) + 5.8, 90, size=3.0, halfw=1.0)
    sh.text(xcut - 4.0, py0 + s * (290.24 - zw0) + 5.0, "D", 8.0, bold=True, anchor="c")
    sh.text(xcut - 4.0, py0 - 4.5, "D", 8.0, bold=True, anchor="c")
    # dimensions side view
    xminp = side_pt(46.17, 0)[0]
    xmaxp = side_pt(140.22, 0)[0]
    yminp = side_pt(0, 252.16)[1]
    ymaxp = side_pt(0, 290.24)[1]
    dim_h(
        sh,
        xminp,
        xmaxp,
        py0 + s * (290.24 - zw0) + 10.0,
        "94.1 OVERALL LENGTH",
        from1=ymaxp,
        from2=ymaxp,
        tsize=5.0,
        dy=0.9,
    )
    dim_v(
        sh,
        yminp,
        ymaxp,
        17.5,
        "38.1 OVERALL HEIGHT",
        from1=xminp,
        from2=xminp,
        tsize=5.0,
        dx=0.9,
    )
    # hole pitch aligned dim
    dim_aligned(sh, b1, b2, -14.0, "27.50", tsize=5.0)
    # aero bevel angle leader terminated directly on the 55 deg bevel face
    bevel_pt = side_pt(56.56, 267.0)
    leader(
        sh,
        [bevel_pt, (18.0, 224.0), (18.0, 206.0)],
        "35° AERO BEVEL (2X)",
        tsize=4.4,
        align="l",
    )
    # hole callout with coaxiality Position FCF stacked cleanly beneath it
    hole_lbl = "2X Ø8.00 H7 (+0.015/-0.000) REAMED THRU"
    leader(sh, [b2, (170, 270), (174, 270)], hole_lbl, tsize=4.3, align="l")
    fcf(
        sh,
        175.0,
        263.8,
        [
            ("sym", "position", 5.0),
            ("text", "Ø0.05", 10.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
        ],
        anchor=None,
        h=4.5,
        tsize=4.6,
    )
    sh.text(200.5, 265.4, "(COAXIAL ACROSS BOTH CHEEKS)", 4.0, col=GRAY)
    # datum B on front bore b1 + perpendicularity Ø0.025 | A
    datum(
        sh,
        (b1[0] + 4.0, b1[1] - 2.0),
        201.0,
        224.0,
        "B",
        triangle_dir=0,
        leader_pts=[(201.0, 224.0)],
    )
    fcf(
        sh,
        178.0,
        217.0,
        [
            ("sym", "perpendicularity", 5.0),
            ("text", "Ø0.025", 11.0),
            ("text", "A", 4.5),
        ],
        anchor=(b1[0] + 3.5, b1[1] - 2.0),
        h=4.5,
        tsize=4.6,
        leader_pts=[(b1[0] + 3.5, b1[1] - 2.0), (176.0, 219.5)],
    )
    # datum C on rear bore b2 + TP Ø0.05 | A | B
    datum(
        sh,
        (b2[0] + 4.0, b2[1] + 2.0),
        201.0,
        251.0,
        "C",
        triangle_dir=0,
        leader_pts=[(201.0, 251.0)],
    )
    fcf(
        sh,
        178.0,
        244.0,
        [
            ("sym", "position", 5.0),
            ("text", "Ø0.05", 9.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
        ],
        anchor=(b2[0] + 3.5, b2[1] + 2.0),
        h=4.5,
        tsize=4.6,
        leader_pts=[(b2[0] + 3.5, b2[1] + 2.0), (176.0, 246.5)],
    )
    sh.text(82, 195.5, "SIDE VIEW (XZ)  SCALE 1.5:1", 6.2, bold=True, anchor="c")
    # ===== Top View +Z scale 1.5:1 =====
    s = 1.5
    tx0 = 24.0
    ty0 = 112.0

    def top_pt(X, Y):
        return (tx0 + s * (X - xw0), ty0 + s * (Y + 357.0))

    x0t = top_pt(46.17, 0)[0]
    x1t = top_pt(140.22, 0)[0]
    y0t = top_pt(0, -357.0)[1]
    y1t = top_pt(0, -323.0)[1]
    # outer rectangle
    sh.rect(x0t, y0t, x1t - x0t, y1t - y0t, 0.5, black, fill=white)
    # slot walls at Y=-346.25 and -333.75
    ys1 = top_pt(0, -346.25)[1]
    ys2 = top_pt(0, -333.75)[1]
    sh.line(x0t, ys1, x1t, ys1, 0.4, black)
    sh.line(x0t, ys2, x1t, ys2, 0.4, black)
    # bevel break lines at X=65.7,130.6 (top face transitions)
    for X in (65.7, 130.6):
        px = top_pt(X, 0)[0]
        sh.line(px, y0t, px, y1t, 0.25, GRAY)
    # hidden coaxial bores lines at X bolt centers across width
    for X in (80.052, 107.225):
        px = top_pt(X, 0)[0]
        sh.line(px, y0t, px, ys1, 0.2, GRAY, dash=[2.0, 1.2])
        sh.line(px, ys2, px, y1t, 0.2, GRAY, dash=[2.0, 1.2])
    # centerline
    centerline(sh, x0t - 3, top_pt(0, -340)[1], x1t + 3, top_pt(0, -340)[1], w=0.2)
    # dims top view
    dim_h(
        sh,
        x0t,
        x1t,
        y1t + 8.0,
        "94.1 OVERALL LENGTH",
        from1=y1t,
        from2=y1t,
        tsize=5.0,
        dy=0.9,
    )
    # chain width dims right
    dim_v(sh, y0t, ys1, 173.0, "10.75", from1=x1t, from2=x1t, tsize=4.8, dx=0.9)
    dim_v(
        sh,
        ys1,
        ys2,
        173.0,
        "12.50 +0.15/+0.05",
        from1=x1t,
        from2=x1t,
        tsize=4.5,
        dx=0.9,
    )
    dim_v(sh, ys2, y1t, 173.0, "10.75 (2X)", from1=x1t, from2=x1t, tsize=4.6, dx=0.9)
    dim_v(
        sh,
        y0t,
        y1t,
        186.0,
        "(34.0) OVERALL WIDTH (10.75+12.50+10.75=34.00)",
        from1=x1t + 13.0,
        from2=x1t + 13.0,
        tsize=4.6,
        dx=0.9,
    )
    sh.text(83, 103.5, "TOP VIEW (+Z)  SCALE 1.5:1", 6.2, bold=True, anchor="c")
    # ===== Section D-D scale 2:1 =====
    s = 2.0
    sx0 = 24.0
    sy0 = 32.0

    def secd_pt(Y, Z):
        return (sx0 + s * (Y + 357.0), sy0 + s * (Z - 256.29))

    loops = [
        np.array([secd_pt(y, z) for y, z in l["pts"]]) for l in GEOM["clevis_secD"]
    ]
    for l in loops:
        sh.poly([tuple(p) for p in l], True, 0.5, black, fill=white)
    draw_hatch(sh, loops, spacing=1.15, angle=45, col=GRAY, w=0.18)
    # centerline bore axis at z=270.54
    yc_bore = secd_pt(0, 270.54)[1]
    centerline(sh, sx0 - 2, yc_bore, secd_pt(-323, 0)[0] + 2, yc_bore, w=0.2)
    centerline(
        sh,
        secd_pt(-340, 0)[0],
        sy0 - 2,
        secd_pt(-340, 0)[0],
        secd_pt(0, 284.0)[1] + 2,
        w=0.2,
    )
    # dimensions section: slot width, cheek thickness? top view has; section: slot depth, floor thickness, bore dia
    # overall width bottom
    xL = secd_pt(-357, 0)[0]
    xR = secd_pt(-323, 0)[0]
    xw1 = secd_pt(-346.25, 0)[0]
    xw2 = secd_pt(-333.75, 0)[0]
    dim_h(sh, xL, xR, sy0 - 8.5, "(34.0)", from1=sy0, from2=sy0, tsize=4.9, dy=0.9)
    # slot width dim above section
    dim_h(
        sh,
        xw1,
        xw2,
        secd_pt(0, 284.0)[1] + 5.0,
        "12.50 +0.15/+0.05",
        from1=secd_pt(0, 283.63)[1],
        from2=secd_pt(0, 283.63)[1],
        tsize=4.5,
        dy=0.9,
        side="out",
    )
    # cheek wall dims
    dim_h(
        sh,
        xL,
        xw1,
        secd_pt(0, 284.0)[1] + 10.0,
        "10.75",
        from1=secd_pt(0, 283.63)[1],
        from2=secd_pt(0, 283.63)[1],
        tsize=4.5,
        dy=0.9,
        side="out",
    )
    dim_h(
        sh,
        xw2,
        xR,
        secd_pt(0, 284.0)[1] + 10.0,
        "10.75",
        from1=secd_pt(0, 283.63)[1],
        from2=secd_pt(0, 283.63)[1],
        tsize=4.5,
        dy=0.9,
        side="out",
    )
    # slot depth vertical right of section
    y_top = secd_pt(0, 283.63)[1]
    y_floor = secd_pt(0, 260.05)[1]
    dim_v(
        sh,
        y_floor,
        y_top,
        xR + 11.0,
        "23.6 SLOT DEPTH",
        from1=xw2,
        from2=xw2,
        tsize=4.6,
        dx=0.9,
    )
    # floor thickness vertical with outside arrows at slot center
    xc_ = secd_pt(-340, 0)[0]
    y_bot_slot = secd_pt(0, 256.44)[1]
    dim_v(
        sh,
        y_bot_slot,
        y_floor,
        xc_,
        "",
        from1=xc_,
        from2=xc_,
        tsize=4.2,
        dx=0.0,
        side="out",
    )
    sh.text(xc_, 45.8, "3.6 FLOOR THK", 4.2, anchor="c", mask=True)
    # bore diameter dim vertical at right cheek? across gap in right cheek at z 267.29..273.78
    yhb = secd_pt(0, 267.29)[1]
    yht = secd_pt(0, 273.78)[1]
    dim_v(
        sh,
        yhb,
        yht,
        xR + 5.0,
        "Ø8.00 H7",
        from1=xR - 8,
        from2=xR - 8,
        tsize=4.4,
        dx=0.9,
        side="out",
    )
    # Datum A + Flatness 0.025 directly on left inner slot cheek face, inside clear slot whitespace
    datum(
        sh,
        (xw1, 78.5),
        55.0,
        78.5,
        "A",
        triangle_dir=0,
        leader_pts=[(55.0, 78.5)],
    )
    fcf(
        sh,
        51.5,
        69.5,
        [("sym", "flatness", 5.0), ("text", "0.025", 10.0)],
        anchor=(xw1, 72.0),
        h=4.5,
        tsize=4.6,
        leader_pts=[(xw1, 72.0), (49.5, 71.75), (51.5, 71.75)],
    )
    sh.text(112.0, 93.5, "DATUM A: SLOT CHEEK FACE", 4.0, col=GRAY)
    # Parallelism 0.05 | A on opposing right inner slot cheek face
    fcf(
        sh,
        112.0,
        86.25,
        [("sym", "parallelism", 5.0), ("text", "0.05", 9.0), ("text", "A", 4.5)],
        anchor=(xw2, 80.0),
        h=4.5,
        tsize=4.6,
        leader_pts=[(xw2, 80.0), (68.0, 80.0), (68.0, 88.5), (112.0, 88.5)],
    )
    # Profile 0.15 | A | B | C leader terminated directly on bottom contoured airfoil mating surface
    cpts = np.array(GEOM["clevis_secD"][0]["pts"])
    bot_pts = cpts[cpts[:, 1] < cpts[:, 1].min() + 0.35]
    bidx = int(np.argmin(np.abs(bot_pts[:, 0] + 340.0)))
    prof_anchor = secd_pt(float(bot_pts[bidx, 0]), float(bot_pts[bidx, 1]))
    fcf(
        sh,
        112.0,
        44.0,
        [
            ("sym", "profile", 5.0),
            ("text", "0.15", 9.0),
            ("text", "A", 4.5),
            ("text", "B", 4.5),
            ("text", "C", 4.5),
        ],
        anchor=prof_anchor,
        h=4.5,
        tsize=4.6,
        leader_pts=[
            prof_anchor,
            (64.0, 28.5),
            (108.0, 28.5),
            (108.0, 46.25),
            (112.0, 46.25),
        ],
    )
    sh.text(
        58.0,
        15.5,
        "SECTION D-D  SCALE 2:1  (AT FRONT BOLT AXIS)",
        5.8,
        bold=True,
        anchor="c",
    )
    # iso
    iso_rect = (322.0, 184.0, 82.0, 52.0)
    sh.text(
        iso_rect[0] + iso_rect[2] / 2,
        iso_rect[1] - 4.0,
        "ISOMETRIC REFERENCE VIEW",
        5.0,
        anchor="c",
    )
    sh.save()
    return iso_rect


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("all", "1"):
        p = os.path.join(OUT, "RW-101-ASSY_revB2.pdf")
        ir = sheet1(p)
        overlay_iso(p, os.path.join(SCR, "iso_assembly.pdf"), ISO_CLIPS["assembly"], ir)
        export_png(p, os.path.join(OUT, "RW-101-ASSY_revB2.png"))
        print("sheet1 done")
    if what in ("all", "2"):
        p = os.path.join(OUT, "RW-101-001_revB2.pdf")
        ir = sheet2(p)
        overlay_iso(p, os.path.join(SCR, "iso_upright.pdf"), ISO_CLIPS["upright"], ir)
        export_png(p, os.path.join(OUT, "RW-101-001_revB2.png"))
        print("sheet2 done")
    if what in ("all", "3"):
        p = os.path.join(OUT, "RW-101-002_revB2.pdf")
        ir = sheet3(p)
        overlay_iso(p, os.path.join(SCR, "iso_clevis.pdf"), ISO_CLIPS["clevis"], ir)
        export_png(p, os.path.join(OUT, "RW-101-002_revB2.png"))
        print("sheet3 done")
    if what in ("all", "merge"):
        merged = os.path.join(OUT, "swan_neck_wing_drawing_package_revB2.pdf")
        doc = pymupdf.open()
        for fn in (
            "RW-101-ASSY_revB2.pdf",
            "RW-101-001_revB2.pdf",
            "RW-101-002_revB2.pdf",
        ):
            src = pymupdf.open(os.path.join(OUT, fn))
            doc.insert_pdf(src)
            src.close()
        doc.set_metadata(
            {
                "title": "GT SWAN-NECK REAR WING DRAWING PACKAGE REV B2",
                "author": "Ajeet Krishnasamy",
            }
        )
        doc.save(merged, garbage=4, deflate=True)
        doc.close()
        print("merged package done")
