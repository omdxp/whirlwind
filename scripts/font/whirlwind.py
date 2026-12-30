# Whirlwind's own typeface, drawn by this script: `python
# scripts/font/whirlwind.py OUTDIR` writes Whirlwind-Regular.ttf and
# Whirlwind-Bold.ttf there. Every bowl turns: its top left and bottom right
# corners are wide and the other two tight, so a round letter looks
# caught spinning, and strokes end cut at a slant, as if blown. The rest
# is plain, squared and open, to be read at any size.
#
# A letter is strokes along its middle lines, each corner rounded by its
# own radius, joined into one outline. Needs fonttools and skia-pathops:
# `pip install --target vendor/python fonttools skia-pathops`.
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "vendor", "python"))
import icons
import pathops
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

EM = 1000
CAP = 700
LOW = 520
TALL = 740
DEEP = -190
# How far round a corner's curve is pulled toward the corner: past a
# circle's 0.5523, for squarer shoulders.
PULL = 0.62
# How far a slanted end leans, over how thick its stroke is.
SLANT = 0.36


class Pen:
    """Draws one glyph's strokes, `w` thick going up and a little less
    going across, onto one path."""

    def __init__(self, w):
        self.w = w
        self.h = w * 0.9
        self.path = pathops.Path()

    def thick(self, dx, dy):
        across = abs(dx) / math.hypot(dx, dy)
        return (self.w + (self.h - self.w) * across ** 4) * 0.5

    def stroke(self, *points, start=0.0, end=0.0, closed=False):
        """A stroke through `points`, each (x, y) or (x, y, radius of its
        corner); its ends cut square, or slanted by `start` and `end`."""
        pts = [(p[0], p[1], p[2] if len(p) > 2 else 0.0) for p in points]
        n = len(pts)
        segs = []
        for i in range(n if closed else n - 1):
            a, b = pts[i], pts[(i + 1) % n]
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
            segs.append((a, b, u, self.thick(*u)))
        sides = []
        for side in (1, -1):
            out = []
            for i in range(n):
                before = segs[i - 1] if closed or i > 0 else None
                after = segs[i % len(segs)] if closed or i < n - 1 else None
                x, y, r = pts[i]
                if before is None or after is None:
                    s = after or before
                    u, t = s[2], s[3]
                    lean = (start if before is None else end) * t * 2 * SLANT * side
                    out.append(((x - u[1] * t * side + u[0] * lean, y + u[0] * t * side + u[1] * lean),))
                    continue
                (u, t), (v, q) = before[2:], after[2:]
                turn = u[0] * v[1] - u[1] * v[0]
                if abs(turn) < 1e-6:
                    out.append(((x - u[1] * t * side, y + u[0] * t * side),))
                    continue
                # Where the two offset edges cross.
                ax, ay = x - u[1] * t * side, y + u[0] * t * side
                bx, by = x - v[1] * q * side, y + v[0] * q * side
                k = ((bx - ax) * v[1] - (by - ay) * v[0]) / turn
                cx, cy = ax + u[0] * k, ay + u[1] * k
                half = (t + q) * 0.5
                round_ = max(0.0, r - half if (turn > 0) == (side > 0) else (r + half if r > 0 else 0.0))
                if round_ < 1:
                    out.append(((cx, cy),))
                    continue
                angle = math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1])))
                back = round_ * math.tan(angle * 0.5)
                pull = back * PULL
                p0 = (cx - u[0] * back, cy - u[1] * back)
                p3 = (cx + v[0] * back, cy + v[1] * back)
                out.append((p0, (p0[0] + u[0] * pull, p0[1] + u[1] * pull), (p3[0] - v[0] * pull, p3[1] - v[1] * pull), p3))
            sides.append(out)
        shape = pathops.Path()
        pen = shape.getPen()

        def run(corners, first):
            for c in corners:
                if first:
                    pen.moveTo(c[0])
                    first = False
                else:
                    pen.lineTo(c[0])
                if len(c) == 4:
                    pen.curveTo(*c[1:])

        back = [tuple(reversed(c)) for c in reversed(sides[1])]
        if closed:
            run(sides[0], True)
            pen.closePath()
            run(back, True)
            pen.closePath()
            shape.fillType = pathops.FillType.EVEN_ODD
            shape.simplify()
        else:
            run(sides[0], True)
            run(back, False)
            pen.closePath()
        self.add(shape)

    def ring(self, x0, y0, x1, y1, tl=None, tr=None, br=None, bl=None):
        """A bowl filling the box, turning."""
        t, h = self.w / 2, self.h / 2
        size = min(x1 - x0, y1 - y0)
        wide, tight = size * 0.44, size * 0.17
        self.stroke((x0 + t, y0 + h, tight if bl is None else bl), (x0 + t, y1 - h, wide if tl is None else tl),
                    (x1 - t, y1 - h, tight if tr is None else tr), (x1 - t, y0 + h, wide if br is None else br), closed=True)

    def poly(self, *points):
        shape = pathops.Path()
        pen = shape.getPen()
        pen.moveTo(points[0])
        for p in points[1:]:
            pen.lineTo(p)
        pen.closePath()
        self.add(shape)

    def dot(self, x, y, size=None):
        """A square dot at its lower left corner, leaning as ends do."""
        s = (size or self.w * 1.16)
        lean = s * SLANT * 0.5
        self.poly((x, y), (x + s - lean, y), (x + s, y + s), (x + lean, y + s))

    def add(self, shape):
        self.path = pathops.op(self.path, shape, pathops.PathOp.UNION)

    def cut(self, shape):
        self.path = pathops.op(self.path, shape, pathops.PathOp.DIFFERENCE)

    def within(self, y0, y1, x0=-2000, x1=4000):
        """Cuts off what a slanted stroke's ends leave outside."""
        box = pathops.Path()
        pen = box.getPen()
        pen.moveTo((x0, y0))
        for p in ((x1, y0), (x1, y1), (x0, y1)):
            pen.lineTo(p)
        pen.closePath()
        self.path = pathops.op(self.path, box, pathops.PathOp.INTERSECTION)

    def reach(self, x0, y0, x1, y1):
        """Half how wide a slanted stroke is, measured straight across."""
        dx, dy = x1 - x0, y1 - y0
        return self.thick(dx, dy) * math.hypot(dx, dy) / abs(dy)

    def slash(self, x0, y0, x1, y1):
        """A slanted stroke through both points and on past them, for
        `within` to cut level."""
        self.stroke((x0 - (x1 - x0) * 0.4, y0 - (y1 - y0) * 0.4), (x1 + (x1 - x0) * 0.4, y1 + (y1 - y0) * 0.4))


GLYPHS = {}


def glyph(chars, width, sides=(58, 58)):
    """Registers a glyph drawn in a box `width` wide with `sides` of room
    left and right of it."""
    def keep(draw):
        for c in chars:
            GLYPHS[c] = (draw, width, sides)
        return draw
    return keep


STEM = (74, 74)
DIAG = (18, 18)


# Capitals.
@glyph("A", 600, DIAG)
def _(p, W):
    t = p.w * 0.54
    p.slash(t, 0, W / 2, CAP)
    p.slash(W - t, 0, W / 2, CAP)
    p.stroke((W * 0.2, CAP * 0.25), (W * 0.8, CAP * 0.25))
    p.within(0, CAP)


@glyph("B", 520, (74, 52))
def _(p, W):
    m = CAP * 0.53
    p.ring(0, m - p.h / 2, W * 0.93, CAP, tl=0, bl=0, tr=70, br=110)
    p.ring(0, 0, W, m + p.h / 2, tl=0, bl=0, tr=110)


@glyph("C", 530, (58, 40))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W, CAP - h), (t, CAP - h, 235), (t, h, 95), (W, h), start=1, end=-1)


@glyph("D", 550, (74, 58))
def _(p, W):
    p.ring(0, 0, W, CAP, tl=0, bl=0)


@glyph("E", 460, (74, 44))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W, CAP - h), (t, CAP - h), (t, h), (W, h), start=1, end=-1)
    p.stroke((t, CAP * 0.52), (W * 0.9, CAP * 0.52), end=1)


@glyph("F", 450, (74, 30))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W, CAP - h), (t, CAP - h), (t, 0), start=1)
    p.stroke((t, CAP * 0.49), (W * 0.88, CAP * 0.49), end=1)


@glyph("G", 560)
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.97, CAP - h), (t, CAP - h, 235), (t, h, 95), (W - t, h, 170), (W - t, CAP * 0.47), (W * 0.52, CAP * 0.47), start=1, end=1)


@glyph("H", 550, STEM)
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))
    p.stroke((W - p.w / 2, 0), (W - p.w / 2, CAP))
    p.stroke((0, CAP * 0.52), (W, CAP * 0.52))


@glyph("I", None, STEM)
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))


@glyph("J", 440, (36, 70))
def _(p, W):
    p.stroke((W - p.w / 2, CAP), (W - p.w / 2, p.h / 2, 215), (0, p.h / 2), end=1)


def kay(p, W, top, up, foot, tall):
    """An arm from the stem at `foot` of `top` up to its right, and a leg
    from `up` of the way along it."""
    p.slash(p.w * 0.3, top * foot, W - p.w * 0.6, top)
    p.within(0, top, p.w * 0.5)
    x0, y0, x1, y1 = p.w * 0.3, top * foot, W - p.w * 0.6, top
    x, y = x0 + (x1 - x0) * up, y0 + (y1 - y0) * up
    leg = Pen(p.w)
    leg.slash(x, y, x1, 0)
    leg.within(0, top)
    # Only what's under the arm's middle.
    under = pathops.Path()
    pen = under.getPen()
    pen.moveTo((x - (x1 - x0) * 3, y - (y1 - y0) * 3))
    for q in ((x + (x1 - x0) * 3, y + (y1 - y0) * 3), (x + (x1 - x0) * 3, -3000), (x - (x1 - x0) * 3, -3000)):
        pen.lineTo(q)
    pen.closePath()
    p.add(pathops.op(leg.path, under, pathops.PathOp.INTERSECTION))
    p.stroke((p.w / 2, 0), (p.w / 2, tall))


@glyph("K", 545, (74, 14))
def _(p, W):
    kay(p, W, CAP, 0.36, 0.24, CAP)


@glyph("L", 440, (74, 26))
def _(p, W):
    p.stroke((p.w / 2, CAP), (p.w / 2, p.h / 2), (W, p.h / 2), end=-1)


@glyph("M", 700, STEM)
def _(p, W):
    p.slash(W * 0.5, CAP * 0.2, p.w * 0.5, CAP)
    p.slash(W * 0.5, CAP * 0.2, W - p.w * 0.5, CAP)
    p.within(CAP * 0.2, CAP, 0, W)
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))
    p.stroke((W - p.w / 2, 0), (W - p.w / 2, CAP))


@glyph("N", 570, STEM)
def _(p, W):
    p.slash(W - p.w * 0.62, 0, p.w * 0.62, CAP)
    p.within(0, CAP, 0, W)
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))
    p.stroke((W - p.w / 2, 0), (W - p.w / 2, CAP))


@glyph("O", 590)
def _(p, W):
    p.ring(0, 0, W, CAP)


@glyph("P", 520, (74, 36))
def _(p, W):
    p.ring(0, CAP * 0.36, W, CAP, tl=0, bl=0, tr=80, br=190)
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))


@glyph("Q", 590)
def _(p, W):
    p.ring(0, 0, W, CAP)
    q = Pen(p.w)
    q.slash(W * 0.6, CAP * 0.28, W * 0.96, -CAP * 0.1)
    q.within(-CAP * 0.1, CAP * 0.28)
    p.add(q.path)


@glyph("R", 540, (74, 26))
def _(p, W):
    p.slash(W - p.w * 0.6, 0, W * 0.44, CAP * 0.42)
    p.within(0, CAP * 0.42)
    p.ring(0, CAP * 0.36, W * 0.97, CAP, tl=0, bl=0, tr=80, br=190)
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))


def ess(p, W, top):
    t, h, m = p.w / 2, p.h / 2, top * 0.52
    k = top / CAP
    p.stroke((W * 0.96, top - h), (t, top - h, 200 * k), (t, m, 80 * k), (W - t, m, 80 * k), (W - t, h, 200 * k), (0, h), start=1, end=1)


@glyph("S", 520, (50, 50))
def _(p, W):
    ess(p, W, CAP)


@glyph("T", 520, (24, 24))
def _(p, W):
    p.stroke((0, CAP - p.h / 2), (W, CAP - p.h / 2), start=1, end=1)
    p.stroke((W / 2, 0), (W / 2, CAP - 10))


@glyph("U", 550, (70, 70))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((t, CAP), (t, h, 95), (W - t, h, 240), (W - t, CAP))


def vee(p, W, top):
    t = p.w * 0.54
    p.slash(W / 2, 0, t, top)
    p.slash(W / 2, 0, W - t, top)
    p.within(0, top)


@glyph("V", 590, DIAG)
def _(p, W):
    vee(p, W, CAP)


def double_u(p, W, top):
    """Its middle gust stands lower than its arms, blown over: the
    letter Whirlwind starts with."""
    t = p.w * 0.53
    a, b = W * 0.285, W * 0.715
    peak = top * 0.78
    p.slash(a, 0, t, top)
    p.slash(b, 0, W - t, top)
    p.within(0, top)
    q = Pen(p.w)
    q.slash(a, 0, W / 2, peak)
    q.slash(b, 0, W / 2, peak)
    q.within(0, peak)
    p.add(q.path)


@glyph("W", 860, DIAG)
def _(p, W):
    double_u(p, W, CAP)


def ex(p, W, top):
    t = p.w * 0.58
    p.slash(t, 0, W - t * 1.1, top)
    p.slash(W - t, 0, t * 1.1, top)
    p.within(0, top)


@glyph("X", 570, DIAG)
def _(p, W):
    ex(p, W, CAP)


@glyph("Y", 570, (12, 12))
def _(p, W):
    t = p.w * 0.56
    p.slash(W / 2, CAP * 0.36, t, CAP)
    p.slash(W / 2, CAP * 0.36, W - t, CAP)
    p.within(CAP * 0.36, CAP)
    p.stroke((W / 2, 0), (W / 2, CAP * 0.36 + p.w * 0.12))


def zed(p, W, top):
    h = p.h / 2
    # The slant meets the corners inside its two bars.
    x = p.w * 0.6
    for _ in range(4):
        x = p.reach(x, p.h, W - x, top - p.h)
    p.slash(x, p.h, W - x, top - p.h)
    p.within(p.h * 0.5, top - p.h * 0.5, 0, W)
    p.stroke((W * 0.03, top - h), (W, top - h), start=1)
    p.stroke((0, h), (W * 0.98, h), end=1)


@glyph("Z", 520, (40, 40))
def _(p, W):
    zed(p, W, CAP)


# Small letters.
@glyph("a", 450, (46, 66))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.1, LOW - h), (W - t, LOW - h, 90), (W - t, 0), start=1)
    m = LOW * 0.6
    p.stroke((W - t, m - h * 0.2), (t, m - h * 0.2, 118), (t, h, 60), (W - t, h))


@glyph("b", 490, (66, 52))
def _(p, W):
    p.ring(0, 0, W, LOW, tl=0, bl=0)
    p.stroke((p.w / 2, 0), (p.w / 2, TALL))


def see(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W, LOW - h), (t, LOW - h, 195), (t, h, 78), (W, h), start=1, end=-1)


@glyph("c", 420, (52, 30))
def _(p, W):
    see(p, W)


@glyph("d", 490, (52, 66))
def _(p, W):
    p.ring(0, 0, W, LOW, tr=0, br=0)
    p.stroke((W - p.w / 2, 0), (W - p.w / 2, TALL))


@glyph("e", 480, (52, 44))
def _(p, W):
    t, h, m = p.w / 2, p.h / 2, LOW * 0.5
    p.stroke((t, m), (W - t, m), (W - t, LOW - h, 80), (t, LOW - h, 195), (t, h, 78), (W * 0.95, h), end=-1)


@glyph("f", 320, (24, 10))
def _(p, W):
    x = W * 0.34
    p.stroke((W, TALL - p.h / 2), (x, TALL - p.h / 2, 150), (x, 0), start=1)
    p.stroke((0, LOW - p.h / 2), (W * 0.92, LOW - p.h / 2), start=1, end=1)


@glyph("g", 490, (52, 66))
def _(p, W):
    p.ring(0, 0, W, LOW, tr=0, br=0)
    p.stroke((W - p.w / 2, LOW), (W - p.w / 2, DEEP + p.h / 2, 165), (W * 0.1, DEEP + p.h / 2), end=1)


def arch(p, x0, x1, top):
    t, h = p.w / 2, p.h / 2
    p.stroke((x0 + t, top - h), (x1 - t, top - h, 118), (x1 - t, 0))


@glyph("h", 470, (66, 62))
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, TALL))
    arch(p, 0, W, LOW)


@glyph("i", None, (66, 66))
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, LOW))
    p.dot(-p.w * 0.08, LOW + p.w * 0.9)


@glyph("ı", None, (66, 66))
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, LOW))


@glyph("j", 200, (-50, 66))
def _(p, W):
    p.stroke((W - p.w / 2, LOW), (W - p.w / 2, DEEP + p.h / 2, 110), (0, DEEP + p.h / 2), end=1)
    p.dot(W - p.w * 1.08, LOW + p.w * 0.9)


@glyph("k", 460, (66, 10))
def _(p, W):
    kay(p, W, LOW, 0.36, 0.2, TALL)


@glyph("l", 190, (66, 20))
def _(p, W):
    p.stroke((p.w / 2, TALL), (p.w / 2, p.h / 2, 90), (W, p.h / 2), end=-1)


@glyph("m", 760, (66, 62))
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, LOW))
    arch(p, 0, W, LOW)
    p.stroke((W / 2, 0), (W / 2, LOW - p.h / 2))


@glyph("n", 470, (66, 62))
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, LOW))
    arch(p, 0, W, LOW)


@glyph("o", 500, (52, 52))
def _(p, W):
    p.ring(0, 0, W, LOW)


@glyph("p", 490, (66, 52))
def _(p, W):
    p.ring(0, 0, W, LOW, tl=0, bl=0)
    p.stroke((p.w / 2, DEEP), (p.w / 2, LOW))


@glyph("q", 490, (52, 66))
def _(p, W):
    p.ring(0, 0, W, LOW, tr=0, br=0)
    p.stroke((W - p.w / 2, DEEP), (W - p.w / 2, LOW))


@glyph("r", 310, (66, 6))
def _(p, W):
    p.stroke((p.w / 2, 0), (p.w / 2, LOW - p.h / 2, 40), (W, LOW - p.h / 2), end=1)


@glyph("s", 430, (42, 42))
def _(p, W):
    ess(p, W, LOW)


@glyph("t", 320, (20, 24))
def _(p, W):
    x = W * 0.34
    p.stroke((x, LOW + 135), (x, p.h / 2, 125), (W, p.h / 2), start=1, end=-1)
    p.stroke((0, LOW - p.h / 2), (W * 0.96, LOW - p.h / 2), start=1, end=1)


@glyph("u", 470, (62, 66))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((t, LOW), (t, h, 118), (W - t, h))
    p.stroke((W - t, 0), (W - t, LOW))


@glyph("v", 470, (12, 12))
def _(p, W):
    vee(p, W, LOW)


@glyph("w", 710, (14, 14))
def _(p, W):
    double_u(p, W, LOW)


@glyph("x", 460, (14, 14))
def _(p, W):
    ex(p, W, LOW)


@glyph("y", 480, (12, 12))
def _(p, W):
    t = p.w * 0.54
    p.slash(W / 2, 0, t, LOW)
    p.within(0, LOW)
    q = Pen(p.w)
    x = W / 2
    lean = (W - t - x) / LOW
    q.slash(x + lean * DEEP, DEEP, W - t, LOW)
    q.within(DEEP, LOW)
    p.add(q.path)


@glyph("z", 430, (34, 34))
def _(p, W):
    zed(p, W, LOW)


# Figures, all as wide as one another, so numbers don't jump about.
FIG = 500
FIGS = (50, 50)


@glyph("0", FIG, FIGS)
def _(p, W):
    p.ring(0, 0, W, CAP)


@glyph("1", FIG, FIGS)
def _(p, W):
    x = W * 0.56
    p.stroke((x, 0), (x, CAP))
    p.stroke((W * 0.12, CAP - p.h * 1.3), (x, CAP - p.h * 0.5), start=1)
    p.within(0, CAP)
    p.stroke((W * 0.14, p.h / 2), (W * 0.94, p.h / 2), start=1, end=1)


@glyph("2", FIG, FIGS)
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.03, CAP - h), (W - t, CAP - h, 120), (W - t, CAP * 0.5, 100), (t, CAP * 0.5, 175), (t, h), (W, h), start=1, end=1)


@glyph("3", FIG, FIGS)
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.03, CAP - h), (W - t * 1.3, CAP - h, 90), (W - t * 1.3, CAP * 0.53, 60), (W * 0.24, CAP * 0.53), start=1, end=1)
    p.stroke((W * 0.5, CAP * 0.53), (W - t, CAP * 0.53, 80), (W - t, h, 180), (0, h), end=1)


@glyph("4", FIG, FIGS)
def _(p, W):
    y = CAP * 0.245
    x = p.reach(p.w * 0.5, y - p.h / 2, W * 0.42, CAP)
    p.slash(x, y - p.h / 2, W * 0.42, CAP)
    p.within(y - p.h / 2, CAP, 0)
    p.stroke((x, y), (W, y), end=1)
    p.stroke((W * 0.76, 0), (W * 0.76, CAP * 0.56))


@glyph("5", FIG, FIGS)
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.95, CAP - h), (t, CAP - h), (t, CAP * 0.56), (W - t, CAP * 0.56, 90), (W - t, h, 185), (0, h), start=1, end=1)


def six(p, W, flip=False):
    t, h = p.w / 2, p.h / 2
    pts = [(W * 0.93, CAP - h), (t, CAP - h, 215), (t, h, 90), (W - t, h, 180), (W - t, CAP * 0.56, 85), (t, CAP * 0.56)]
    if flip:
        pts = [(W - q[0], CAP - q[1]) + tuple(q[2:]) for q in pts]
    p.stroke(*pts, start=1)


@glyph("6", FIG, FIGS)
def _(p, W):
    six(p, W)


@glyph("7", FIG, FIGS)
def _(p, W):
    x = p.reach(W * 0.3, 0, W - p.w * 0.6, CAP - p.h)
    p.slash(W * 0.3, 0, W - x, CAP - p.h)
    p.within(0, CAP - p.h * 0.5, 0, W)
    p.stroke((0, CAP - p.h / 2), (W, CAP - p.h / 2), start=1)


@glyph("8", FIG, FIGS)
def _(p, W):
    m = CAP * 0.53
    p.ring(W * 0.035, m - p.h / 2, W * 0.965, CAP, bl=70, br=90)
    p.ring(0, 0, W, m + p.h / 2, tl=100, tr=70)


@glyph("9", FIG, FIGS)
def _(p, W):
    six(p, W, True)


# Marks.
@glyph(" ", 250, (0, 0))
def _(p, W):
    pass


GLYPHS["\u00a0"] = GLYPHS[" "]


@glyph(".", None, (56, 56))
def _(p, W):
    p.dot(0, 0)


def tick(p, x, y):
    """A comma's shape hung from a dot at (x, y)."""
    s = p.w * 1.16
    p.poly((x + s * 0.05, y), (x + s, y + s), (x + s * 0.18, y + s))
    p.poly((x + s * 0.18, y + s), (x + s, y + s), (x + s * 0.82, y + s * 0.1), (x + s * 0.3, y - s * 0.75), (x - s * 0.08, y - s * 0.75))


@glyph(",", None, (56, 56))
def _(p, W):
    tick(p, 0, 0)


@glyph(":", None, (62, 62))
def _(p, W):
    p.dot(0, 0)
    p.dot(0, LOW - p.w * 1.16)


@glyph(";", None, (62, 62))
def _(p, W):
    tick(p, 0, 0)
    p.dot(0, LOW - p.w * 1.16)


def bang(p, up):
    s = p.w * 1.16
    a, b = (s * 1.7, CAP) if up else (LOW - s * 1.7, LOW - CAP)
    d = 1 if up else -1
    lean = 0.12 * s
    p.poly((s * 0.24, a), (s * 0.76, a), (s + lean, b), (lean, b))
    p.dot(0, 0 if up else LOW - s)


@glyph("!", None, (62, 62))
def _(p, W):
    bang(p, True)


@glyph("¡", None, (62, 62))
def _(p, W):
    bang(p, False)


@glyph("?", 430, (36, 40))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((0, CAP - h), (W - t, CAP - h, 105), (W - t, CAP * 0.5, 130), (W * 0.42, CAP * 0.5, 40), (W * 0.42, CAP * 0.27), start=1, end=0)
    p.dot(W * 0.42 - p.w * 0.58, 0)


@glyph("¿", 430, (40, 36))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    y = LOW - CAP
    p.stroke((W, y + h), (t, y + h, 105), (t, y + CAP * 0.5, 130), (W * 0.58, y + CAP * 0.5, 40), (W * 0.58, y + CAP * 0.73), start=1)
    p.dot(W * 0.58 - p.w * 0.58, LOW - p.w * 1.16)


def bar(p, x, y0, y1):
    p.poly((x, y0), (x + p.w * 0.86, y0), (x + p.w, y1), (x + p.w * 0.06, y1))


@glyph("'", None, (54, 54))
def _(p, W):
    bar(p, 0, CAP * 0.66, CAP)


@glyph('"', None, (54, 54))
def _(p, W):
    bar(p, 0, CAP * 0.66, CAP)
    bar(p, p.w * 1.75, CAP * 0.66, CAP)


def quote(p, x, opens):
    s = p.w
    y = CAP - s
    if opens:
        p.poly((x + s * 0.7, y + s), (x + s * 1.08, y + s), (x + s * 0.86, y), (x + s, y - s * 0.9), (x + s * 0.12, y - s * 0.9), (x, y - s * 0.2))
    else:
        p.poly((x + s * 0.1, y + s), (x + s, y + s), (x + s * 0.94, y + s * 0.3), (x + s * 0.3, y - s * 0.9), (x - s * 0.08, y - s * 0.9), (x + s * 0.14, y))


@glyph("‘", None, (50, 50))
def _(p, W):
    quote(p, 0, True)


@glyph("’", None, (50, 50))
def _(p, W):
    quote(p, 0, False)


@glyph("“", None, (50, 50))
def _(p, W):
    quote(p, 0, True)
    quote(p, p.w * 1.6, True)


@glyph("”", None, (50, 50))
def _(p, W):
    quote(p, 0, False)
    quote(p, p.w * 1.6, False)


def dash(p, W, y=LOW * 0.5):
    p.stroke((0, y), (W, y), start=1, end=1)


@glyph("-\u00ad", 260, (48, 48))
def _(p, W):
    dash(p, W)


@glyph("–", 480, (30, 30))
def _(p, W):
    dash(p, W)


@glyph("—", 860, (30, 30))
def _(p, W):
    dash(p, W)


@glyph("_", 500, (0, 0))
def _(p, W):
    p.stroke((0, -90), (W, -90))


@glyph("/", 380, (10, 10))
def _(p, W):
    p.slash(p.w * 0.5, -60, W - p.w * 0.5, TALL)
    p.within(-60, TALL)


@glyph("\\", 380, (10, 10))
def _(p, W):
    p.slash(W - p.w * 0.5, -60, p.w * 0.5, TALL)
    p.within(-60, TALL)


@glyph("|", None, (80, 80))
def _(p, W):
    p.stroke((p.w / 2, DEEP), (p.w / 2, TALL))


@glyph("¦", None, (80, 80))
def _(p, W):
    p.stroke((p.w / 2, DEEP), (p.w / 2, 225))
    p.stroke((p.w / 2, 325), (p.w / 2, TALL))


def bracket(p, W, flip, r):
    x = lambda v: W - v if flip else v
    p.stroke((x(W), TALL - p.h / 2), (x(p.w / 2), TALL - p.h / 2, r[0]), (x(p.w / 2), -110 + p.h / 2, r[1]), (x(W), -110 + p.h / 2),
             start=-1 if flip else 1, end=1 if flip else -1)


@glyph("(", 210, (62, 30))
def _(p, W):
    bracket(p, W, False, (165, 165))


@glyph(")", 210, (30, 62))
def _(p, W):
    bracket(p, W, True, (165, 165))


@glyph("[", 210, (70, 30))
def _(p, W):
    bracket(p, W, False, (0, 0))


@glyph("]", 210, (30, 70))
def _(p, W):
    bracket(p, W, True, (0, 0))


def brace(p, W, flip):
    x = lambda v: W - v if flip else v
    m = (TALL - 110) / 2
    c = W * 0.5
    p.stroke((x(W), TALL - p.h / 2), (x(c), TALL - p.h / 2, 70), (x(c), m, 60), (x(0), m))
    p.stroke((x(W), -110 + p.h / 2), (x(c), -110 + p.h / 2, 70), (x(c), m, 60), (x(0), m))


@glyph("{", 260, (30, 30))
def _(p, W):
    brace(p, W, False)


@glyph("}", 260, (30, 30))
def _(p, W):
    brace(p, W, True)


MID = CAP * 0.46


@glyph("+", 480, (46, 46))
def _(p, W):
    dash(p, W, MID)
    p.stroke((W / 2, MID - W / 2), (W / 2, MID + W / 2))


@glyph("−", 480, (46, 46))
def _(p, W):
    dash(p, W, MID)


@glyph("=", 480, (46, 46))
def _(p, W):
    dash(p, W, MID - 88)
    dash(p, W, MID + 88)


@glyph("±", 480, (46, 46))
def _(p, W):
    dash(p, W, MID + 60)
    p.stroke((W / 2, MID + 60 - W / 2 + 25), (W / 2, MID + 60 + W / 2 - 25))
    dash(p, W, p.h / 2)


@glyph("×", 420, (60, 60))
def _(p, W):
    a = p.w * 0.35
    p.stroke((a, MID - W / 2 + a), (W - a, MID + W / 2 - a))
    p.stroke((a, MID + W / 2 - a), (W - a, MID - W / 2 + a))


@glyph("÷", 480, (46, 46))
def _(p, W):
    dash(p, W, MID)
    s = p.w * 1.1
    p.dot(W / 2 - s / 2, MID + p.w * 1.15, s)
    p.dot(W / 2 - s / 2, MID - p.w * 1.15 - s, s)


def angle(p, x, W, H, y, left):
    a, b = (x + W, x) if left else (x, x + W)
    q = Pen(p.w)
    q.stroke((a, y + H / 2), (b, y), (a, y - H / 2))
    p.add(q.path)


@glyph("<", 440, (50, 60))
def _(p, W):
    angle(p, p.w * 0.4, W - p.w * 0.6, W * 0.92, MID, True)


@glyph(">", 440, (60, 50))
def _(p, W):
    angle(p, p.w * 0.2, W - p.w * 0.6, W * 0.92, MID, False)


@glyph("«", 420, (40, 44))
def _(p, W):
    angle(p, p.w * 0.4, 130, 290, LOW * 0.5, True)
    angle(p, p.w * 0.4 + 190, 130, 290, LOW * 0.5, True)


@glyph("»", 420, (44, 40))
def _(p, W):
    angle(p, p.w * 0.2, 130, 290, LOW * 0.5, False)
    angle(p, p.w * 0.2 + 190, 130, 290, LOW * 0.5, False)


@glyph("*", 340, (30, 30))
def _(p, W):
    y, r = CAP - W * 0.48, W * 0.48
    for k in range(3):
        a = math.radians(90 + 60 * k + 8)
        p.stroke((W / 2 - math.cos(a) * r, y - math.sin(a) * r), (W / 2 + math.cos(a) * r, y + math.sin(a) * r))


@glyph("#", 580, (30, 30))
def _(p, W):
    for x in (W * 0.27, W * 0.61):
        q = Pen(p.w * 0.9)
        q.slash(x, 0, x + W * 0.12, CAP)
        q.within(0, CAP)
        p.add(q.path)
    p.stroke((0, CAP * 0.33), (W * 0.95, CAP * 0.33), start=1, end=1)
    p.stroke((W * 0.05, CAP * 0.67), (W, CAP * 0.67), start=1, end=1)


@glyph("$", 520, (50, 50))
def _(p, W):
    ess(p, W, CAP)
    p.stroke((W / 2, CAP - 5), (W / 2, CAP + 95))
    p.stroke((W / 2, 5), (W / 2, -95))


@glyph("%", 780, (40, 40))
def _(p, W):
    q = Pen(p.w * 0.84)
    q.ring(0, CAP * 0.5, W * 0.4, CAP)
    q.ring(W * 0.6, 0, W, CAP * 0.5)
    p.add(q.path)
    r = Pen(p.w * 0.84)
    r.slash(W * 0.27, 0, W * 0.73, CAP)
    r.within(0, CAP)
    p.add(r.path)


@glyph("&", 610, (50, 20))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.68, CAP - h), (W * 0.1 + t, CAP - h, 150), (W * 0.1 + t, CAP * 0.54, 60), (W * 0.6, CAP * 0.54), start=1, end=1)
    p.stroke((W * 0.5, CAP * 0.54), (t, CAP * 0.54, 80), (t, h, 90), (W * 0.8 - t, h, 145), (W * 0.8 - t, CAP * 0.34), (W, CAP * 0.34), end=1)


@glyph("@", 820, (46, 46))
def _(p, W):
    q = Pen(p.w * 0.84)
    t = q.w / 2
    y0, y1 = -110, CAP
    q.ring(W * 0.27, CAP * 0.13, W * 0.68, CAP * 0.67, tr=0, br=0)
    q.stroke((W * 0.68 - t, CAP * 0.67), (W * 0.68 - t, CAP * 0.13 + q.h / 2), (W - t, CAP * 0.13 + q.h / 2, 60), (W - t, y1 - t, 110), (t, y1 - t, 290), (t, y0 + t, 120), (W * 0.76, y0 + t), end=-1)
    p.add(q.path)


@glyph("^", 440, (40, 40))
def _(p, W):
    p.stroke((p.w * 0.4, CAP * 0.62), (W / 2, CAP - p.w * 0.72), (W - p.w * 0.4, CAP * 0.62))


def wave(p, x0, x1, y, high):
    a = (x1 - x0)
    p.stroke((x0, y - high * 0.5), (x0 + a * 0.24, y + high * 0.42, a * 0.12), (x0 + a * 0.76, y - high * 0.42, a * 0.12), (x1, y + high * 0.5))


@glyph("~", 480, (46, 46))
def _(p, W):
    wave(p, 0, W, MID, 150)


@glyph("`", 220, (40, 40))
def _(p, W):
    grave(p, W / 2, 0)


@glyph("•", 260, (50, 50))
def _(p, W):
    p.dot(W * 0.1, MID - W * 0.4, W * 0.8)


@glyph("·", None, (60, 60))
def _(p, W):
    p.dot(0, MID - p.w * 0.58)


@glyph("…", 660, (62, 62))
def _(p, W):
    s = p.w * 1.16
    for k in range(3):
        p.dot((W - s) * k / 2, 0)


# Arrows.
def arrow(p, W, turn):
    y = MID
    q = Pen(p.w)
    q.stroke((p.w * 0.6, y), (W, y), start=0, end=0)
    q.stroke((W * 0.42, y + W * 0.34), (p.w * 0.56, y), (W * 0.42, y - W * 0.34))
    c, s = [(1, 0), (0, -1), (-1, 0), (0, 1)][turn]
    out = pathops.Path()
    cx, cy = W / 2, y
    q.path.draw(TransformPen(out.getPen(), (c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy)))
    p.add(out)


for turn, c in enumerate("←↑→↓"):
    @glyph(c, 640, (46, 46))
    def _(p, W, turn=turn):
        arrow(p, W, turn)


# Money, measures and signs.
@glyph("€", 560, (24, 40))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    x = W * 0.12 + t
    p.stroke((W, CAP - h), (x, CAP - h, 235), (x, h, 95), (W, h), start=1, end=-1)
    p.stroke((0, CAP * 0.58), (W * 0.76, CAP * 0.58), start=1, end=1)
    p.stroke((0, CAP * 0.4), (W * 0.72, CAP * 0.4), start=1, end=1)


@glyph("£", 520, (36, 36))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((W * 0.96, CAP - h), (W * 0.24, CAP - h, 180), (W * 0.24, h), start=1)
    p.stroke((0, h), (W, h), end=-1)
    p.stroke((0, CAP * 0.45), (W * 0.74, CAP * 0.45), start=1, end=1)


@glyph("¥", 570, (12, 12))
def _(p, W):
    GLYPHS["Y"][0](p, W)
    p.stroke((W * 0.16, CAP * 0.33), (W * 0.84, CAP * 0.33), start=1, end=1)
    p.stroke((W * 0.16, CAP * 0.16), (W * 0.84, CAP * 0.16), start=1, end=1)


@glyph("¢", 420, (52, 30))
def _(p, W):
    see(p, W)
    p.stroke((W * 0.56, -95), (W * 0.56, LOW + 95))


@glyph("¤", 480, (40, 40))
def _(p, W):
    y = MID
    p.ring(W * 0.14, y - W * 0.36, W * 0.86, y + W * 0.36)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.stroke((W / 2 + sx * W * 0.28, y + sy * W * 0.28), (W / 2 + sx * W * 0.5, y + sy * W * 0.5))


@glyph("§", 420, (50, 50))
def _(p, W):
    q = Pen(p.w * 0.8)
    t, h = q.w / 2, q.h / 2
    y1, y0 = CAP, -110
    a, b = y0 + (y1 - y0) * 0.64, y0 + (y1 - y0) * 0.36
    q.stroke((W * 0.92, y1 - h), (t, y1 - h, 120), (t, a, 60), (W - t, a, 60), (W - t, b, 90), (W * 0.55, b), start=1, end=1)
    q.stroke((W * 0.08, y0 + h), (W - t, y0 + h, 120), (W - t, b, 60), (t, b, 60), (t, a, 90), (W * 0.45, a), start=1, end=1)
    p.add(q.path)


@glyph("¶", 520, (40, 60))
def _(p, W):
    p.ring(0, CAP * 0.42, W * 0.6, CAP, tr=0, br=0)
    p.poly((W * 0.12, CAP * 0.5), (W * 0.6, CAP * 0.5), (W * 0.6, CAP * 0.94), (W * 0.2, CAP * 0.94))
    p.stroke((W * 0.58, -90), (W * 0.58, CAP))
    p.stroke((W - p.w / 2, -90), (W - p.w / 2, CAP))
    p.stroke((W * 0.5, CAP - p.h / 2), (W, CAP - p.h / 2))


@glyph("°", 260, (36, 36))
def _(p, W):
    q = Pen(p.w * 0.82)
    q.ring(0, CAP - W, W, CAP)
    p.add(q.path)


@glyph("¬", 480, (46, 46))
def _(p, W):
    p.stroke((0, MID + 40), (W - p.w / 2, MID + 40), (W - p.w / 2, MID - 130), start=1)


@glyph("µ", 470, (66, 66))
def _(p, W):
    GLYPHS["u"][0](p, W)
    p.stroke((p.w / 2, DEEP), (p.w / 2, 100))


def small(p, c, scale, x, y, heavy=1.35):
    """Glyph `c` drawn small, its strokes kept strong, at (x, y); returns
    where it ends."""
    draw, width, _ = GLYPHS[c]
    q = Pen(p.w * heavy)
    W = width if width is not None else None
    draw(q, W)
    q.path.draw(TransformPen(p.path.getPen(), (scale, 0, 0, scale, x, y)))
    p.path.simplify(fix_winding=True)
    b = q.path.bounds
    return x + b[2] * scale


for c, of in zip("¹²³", "123"):
    @glyph(c, 280, (26, 26))
    def _(p, W, of=of):
        small(p, of, 0.55, 0, CAP * 0.45)

for c, (a, b) in {"¼": "14", "½": "12", "¾": "34"}.items():
    @glyph(c, 760, (36, 36))
    def _(p, W, a=a, b=b):
        q = Pen(p.w * 0.84)
        q.slash(W * 0.3, 0, W * 0.66, CAP)
        q.within(0, CAP)
        p.add(q.path)
        small(p, a, 0.55, 0, CAP * 0.45)
        small(p, b, 0.55, W - 275, 0)


@glyph("ª", 270, (30, 30))
def _(p, W):
    small(p, "a", 0.58, 0, CAP - LOW * 0.58)
    p.stroke((0, CAP * 0.44), (W * 0.97, CAP * 0.44), start=1, end=1)


@glyph("º", 290, (30, 30))
def _(p, W):
    small(p, "o", 0.58, 0, CAP - LOW * 0.58)
    p.stroke((0, CAP * 0.44), (W * 0.97, CAP * 0.44), start=1, end=1)


for c, of in zip("©®", "CR"):
    @glyph(c, 740, (40, 40))
    def _(p, W, of=of):
        q = Pen(p.w * 0.72)
        q.ring(0, 0, W, CAP)
        p.add(q.path)
        small(p, of, 0.5, W / 2 - 0.25 * GLYPHS[of][1], CAP * 0.25, 1.3)


@glyph("™", 640, (30, 30))
def _(p, W):
    x = small(p, "T", 0.46, 0, CAP * 0.54)
    small(p, "M", 0.46, x + 40, CAP * 0.54)


# Letters of more than one part.
@glyph("Æ", 800, (18, 44))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    x = W * 0.46
    p.slash(p.w * 0.54, 0, x, CAP)
    p.within(0, CAP, -500, x + p.w)
    p.stroke((W, CAP - h), (x, CAP - h), start=1)
    p.stroke((x + t, CAP), (x + t, h), (W, h), end=-1)
    p.stroke((x, CAP * 0.52), (W * 0.93, CAP * 0.52), end=1)
    p.stroke((W * 0.18, CAP * 0.25), (x + t, CAP * 0.25))


@glyph("æ", 760, (46, 44))
def _(p, W):
    a = 450 * 0.94
    t, h, m = p.w / 2, p.h / 2, LOW * 0.5
    GLYPHS["a"][0](p, a)
    p.stroke((a - t, m), (W - t, m), (W - t, LOW - h, 80), (a - t, LOW - h, 60), (a - t, h, 60), (W * 0.97, h), end=-1)


@glyph("Ø", 590)
def _(p, W):
    p.ring(0, 0, W, CAP)
    q = Pen(p.w * 0.72)
    q.slash(W * 0.12, -45, W * 0.88, CAP + 45)
    q.within(-45, CAP + 45)
    p.add(q.path)


@glyph("ø", 500, (52, 52))
def _(p, W):
    p.ring(0, 0, W, LOW)
    q = Pen(p.w * 0.72)
    q.slash(W * 0.12, -45, W * 0.88, LOW + 45)
    q.within(-45, LOW + 45)
    p.add(q.path)


@glyph("Ð", 590, (34, 58))
def _(p, W):
    x = 40
    p.ring(x, 0, W, CAP, tl=0, bl=0)
    p.stroke((0 - 10, CAP * 0.52), (W * 0.5, CAP * 0.52), start=1, end=1)


@glyph("ð", 490, (52, 52))
def _(p, W):
    p.ring(0, 0, W, LOW, tr=0)
    p.stroke((W - p.w / 2, LOW * 0.4), (W - p.w / 2, TALL - p.h / 2, 170), (W * 0.3, TALL - p.h / 2), end=1)
    p.stroke((W * 0.42, TALL - p.h * 2.2), (W * 1.04, TALL - p.h * 1.1))


@glyph("Þ", 510, (74, 36))
def _(p, W):
    p.ring(0, CAP * 0.18, W, CAP * 0.82, tl=0, bl=0, tr=80, br=190)
    p.stroke((p.w / 2, 0), (p.w / 2, CAP))


@glyph("þ", 490, (66, 52))
def _(p, W):
    p.ring(0, 0, W, LOW, tl=0, bl=0)
    p.stroke((p.w / 2, DEEP), (p.w / 2, TALL))


@glyph("ß", 500, (66, 46))
def _(p, W):
    t, h = p.w / 2, p.h / 2
    p.stroke((t, 0), (t, TALL - h, 180), (W * 0.86, TALL - h, 80), (W * 0.86, TALL * 0.56, 60), (W * 0.42, TALL * 0.56))
    p.stroke((W * 0.42, TALL * 0.56), (W - t, TALL * 0.56, 80), (W - t, h, 160), (W * 0.36, h), end=1)


# Accents, each over the middle `x`, raised by `up`.
def grave(p, x, up):
    y = LOW + 70 + up
    p.poly((x + p.w * 0.1, y), (x + p.w * 0.95, y), (x - p.w * 0.1, y + 145), (x - p.w * 1.2, y + 145))


def acute(p, x, up):
    y = LOW + 70 + up
    p.poly((x - p.w * 0.1, y), (x - p.w * 0.95, y), (x + p.w * 0.1, y + 145), (x + p.w * 1.2, y + 145))


def hat(p, x, up):
    y = LOW + 70 + up
    q = Pen(p.w * 0.86)
    q.stroke((x - 130, y + 10), (x, y + 112), (x + 130, y + 10))
    q.within(y, y + 170)
    p.add(q.path)


def tilde(p, x, up):
    q = Pen(p.w * 0.82)
    wave(q, x - 145, x + 145, LOW + 135 + up, 80)
    p.add(q.path)


def two_dots(p, x, up):
    s = p.w * 1.08
    for side in (-1, 1):
        p.dot(x + side * 95 - s / 2, LOW + 85 + up, s)


def halo(p, x, up):
    q = Pen(p.w * 0.7)
    q.ring(x - 95, LOW + 50 + up, x + 95, LOW + 225 + up)
    p.add(q.path)


def hook(p, x, up):
    s = p.w
    p.poly((x - s * 0.3, 12), (x + s * 0.5, 12), (x + s * 0.42, -40), (x + s * 0.9, -40), (x + s * 0.5, DEEP), (x - s * 1.1, DEEP),
           (x - s * 0.85, DEEP + s * 0.68), (x - s * 0.02, DEEP + s * 0.68), (x + s * 0.08, -98), (x - s * 0.42, -98))


ACCENTS = {"̀": grave, "́": acute, "̂": hat, "̃": tilde, "̈": two_dots, "̊": halo, "̧": hook}


def accented():
    import unicodedata
    for n in range(0xC0, 0x100):
        c = chr(n)
        parts = unicodedata.normalize("NFD", c)
        if len(parts) != 2:
            continue
        base, mark = parts
        under = "ı" if base == "i" else base
        draw, width, sides = GLYPHS[under]

        def both(p, W, draw=draw, base=base, mark=mark):
            draw(p, W)
            middle = (W if W is not None else p.w) / 2
            if base in "aeu" and mark != "̧":
                middle *= 1.02
            ACCENTS[mark](p, middle, CAP - LOW if base.isupper() else 0)
        GLYPHS[c] = (both, width, sides)
    for c, mark in {"´": acute, "¨": two_dots, "¸": hook, "¯": None}.items():
        def alone(p, W, mark=mark):
            if mark is None:
                p.stroke((0, LOW + 140), (W, LOW + 140), start=1, end=1)
            else:
                mark(p, W / 2, 0)
        GLYPHS[c] = (alone, 300, (20, 20))


# Pairs drawn closer, or further apart, in font units.
KERN = """
languagesystem DFLT dflt;
languagesystem latn dflt;
@A = [A Agrave Aacute Acircumflex Atilde Adieresis Aring];
@V = [V W];
@O = [O C G Q Ograve Oacute Ocircumflex Otilde Odieresis Ccedilla];
@o = [o c d e g q a ograve oacute ocircumflex otilde odieresis eacute egrave ecircumflex edieresis ccedilla agrave aacute acircumflex atilde adieresis aring];
@n = [m n p r u];
@v = [v w y];
@stop = [period comma ellipsis];
@quote = [quotesingle quotedbl quoteright quotedblright quoteleft quotedblleft];
feature kern {
    pos @A @V -52;
    pos @V @A -52;
    pos @A T -46;
    pos T @A -46;
    pos @A Y -56;
    pos Y @A -56;
    pos @A @quote -50;
    pos @quote @A -60;
    pos @A @v -22;
    pos @v @A -18;
    pos L T -56;
    pos L Y -60;
    pos L @V -46;
    pos L @quote -70;
    pos L @v -26;
    pos P @A -48;
    pos P @stop -90;
    pos F @A -40;
    pos F @stop -80;
    pos T @o -64;
    pos T @n -44;
    pos T @v -40;
    pos T s -52;
    pos T z -44;
    pos T @stop -72;
    pos T hyphen -56;
    pos Y @o -52;
    pos Y @n -34;
    pos Y s -44;
    pos Y @stop -84;
    pos Y hyphen -50;
    pos @V @o -28;
    pos @V @n -14;
    pos @V s -22;
    pos @V @stop -66;
    pos @V i 6;
    pos W h 4;
    pos r @stop -56;
    pos r @o -12;
    pos @v @stop -48;
    pos K @O -22;
    pos K @o -14;
    pos K @v -22;
    pos k @o -14;
    pos X @O -20;
    pos R T -12;
    pos R @V -10;
    pos @O @A -12;
    pos @O @V -10;
    pos f @o -10;
    pos f @quote 40;
    pos seven @stop -80;
} kern;
"""


def outline(draw, width, sides, weight):
    pen = Pen(weight)
    # Bold widens what it's drawn in a little.
    wide = None if width is None else width + (weight - 84) * 0.55
    draw(pen, wide)
    if width is None:
        wide = pen.path.bounds[2] if list(pen.path.segments) else 0
        wide = max(wide, weight)
    pen.path.simplify(fix_winding=True, keep_starting_points=False)
    room = [s - (weight - 84) * 0.2 for s in sides]
    return pen.path, wide, room


def build(path, style, weight):
    from fontTools import agl
    names, cmap, glyphs, metrics = [".notdef"], {}, {}, {}
    box = Pen(weight * 0.7)
    box.ring(60, 0, 440, CAP, 0, 0, 0, 0)
    pen = TTGlyphPen(None)
    box.path.draw(Cu2QuPen(pen, 0.6, reverse_direction=True))
    glyphs[".notdef"] = pen.glyph()
    metrics[".notdef"] = (500, 60)
    for c in sorted(GLYPHS):
        name = agl.UV2AGL.get(ord(c), "uni%04X" % ord(c))
        while name in glyphs:
            name += ".alt"
        path_, wide, room = outline(*GLYPHS[c], weight)
        pen = TTGlyphPen(None)
        path_.draw(TransformPen(Cu2QuPen(pen, 0.6, reverse_direction=True), (1, 0, 0, 1, room[0], 0)))
        glyphs[name] = pen.glyph()
        names.append(name)
        cmap[ord(c)] = name
        glyphs[name].recalcBounds(None)
        metrics[name] = (round(wide + room[0] + room[1]), getattr(glyphs[name], "xMin", 0) or 0)
    fb = FontBuilder(EM, isTTF=True)
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=960, descent=-240)
    fb.setupNameTable({
        "familyName": "Whirlwind", "styleName": style, "uniqueFontIdentifier": "Whirlwind-" + style, "fullName": "Whirlwind " + style,
        "psName": "Whirlwind-" + style, "version": "Version 1.000", "copyright": "Copyright (c) 2026 the Whirlwind authors",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(sTypoAscender=960, sTypoDescender=-240, usWinAscent=960, usWinDescent=240, sxHeight=LOW, sCapHeight=CAP,
                usWeightClass=400 if style == "Regular" else 700, fsSelection=0x40 if style == "Regular" else 0x20)
    fb.setupPost()
    addOpenTypeFeaturesFromString(fb.font, KERN)
    fb.font["head"].macStyle = 0 if style == "Regular" else 1
    # The same bytes each time it's built.
    fb.font["head"].created = fb.font["head"].modified = 3849984000
    fb.font.recalcTimestamp = False
    fb.save(path)
    print("FONT", path, len(names), "glyphs", os.path.getsize(path), "bytes")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/fonts/whirlwind"
    os.makedirs(out, exist_ok=True)
    accented()
    icons.register(GLYPHS, outline, CAP)
    build(os.path.join(out, "Whirlwind-Regular.ttf"), "Regular", 84)
    build(os.path.join(out, "Whirlwind-Bold.ttf"), "Bold", 134)


main()
