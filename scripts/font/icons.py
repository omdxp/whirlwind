# The controls a game shows its player, drawn into Whirlwind's typeface
# from U+E000 on: a gamepad's buttons, sticks, triggers and D-pad, the
# mouse, and the two ends and the middle of a key any name fits on. Each is a solid
# badge with its mark cut out of it, a little taller than a capital and
# level with its middle, so it sits in a line of text. `icons.fn` names
# them.
import pathops
from fontTools.pens.transformPen import TransformPen

LOW, HIGH = -90, 790
SIZE = HIGH - LOW
MID = (LOW + HIGH) / 2
# A circle's corner in one curve.
ROUND = 0.5523
# How thick a mark cut out of a badge is.
MARK = 92
SIDES = (36, 36)


def box(x0, y0, x1, y1, *radii):
    """A box with its corners rounded: one radius for all, or the top left,
    top right, bottom right and bottom left ones'."""
    tl, tr, br, bl = radii if len(radii) == 4 else radii * 4
    path = pathops.Path()
    pen = path.getPen()
    k = 1 - ROUND
    pen.moveTo((x0 + bl, y0))
    pen.lineTo((x1 - br, y0))
    pen.curveTo((x1 - br * k, y0), (x1, y0 + br * k), (x1, y0 + br))
    pen.lineTo((x1, y1 - tr))
    pen.curveTo((x1, y1 - tr * k), (x1 - tr * k, y1), (x1 - tr, y1))
    pen.lineTo((x0 + tl, y1))
    pen.curveTo((x0 + tl * k, y1), (x0, y1 - tl * k), (x0, y1 - tl))
    pen.lineTo((x0, y0 + bl))
    pen.curveTo((x0, y0 + bl * k), (x0 + bl * k, y0), (x0 + bl, y0))
    pen.closePath()
    return path


def disc(x, y, r):
    return box(x - r, y - r, x + r, y + r, r)


def poly(*points):
    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo(points[0])
    for p in points[1:]:
        pen.lineTo(p)
    pen.closePath()
    return path


def bar(x0, y0, x1, y1, thick):
    """A straight stroke with round ends."""
    dx, dy = x1 - x0, y1 - y0
    d = (dx * dx + dy * dy) ** 0.5
    nx, ny = -dy / d * thick / 2, dx / d * thick / 2
    path = poly((x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny))
    path.simplify(fix_winding=True)
    for x, y in ((x0, y0), (x1, y1)):
        path = both(path, disc(x, y, thick / 2))
    return path


def both(a, b):
    return pathops.op(a, b, pathops.PathOp.UNION)


def less(a, b):
    return pathops.op(a, b, pathops.PathOp.DIFFERENCE)


def ring(outer, thick, x, y, r):
    return less(outer, disc(x, y, r - thick))


def arrow(x, y, dx, dy, size):
    """A triangle at (x, y) pointing along (dx, dy)."""
    return poly((x + dx * size, y + dy * size), (x - dy * size - dx * size * 0.2, y + dx * size - dy * size * 0.2),
                (x + dy * size - dx * size * 0.2, y - dx * size - dy * size * 0.2))


WAYS = [(-1, 0), (1, 0), (0, 1), (0, -1)]


def register(glyphs, outline, cap):
    """Adds every icon to `glyphs`; letters in them are the typeface's own,
    made by `outline`."""
    def word(text, x, y, tall, weight=132):
        """`text` with its capitals `tall`, its middle at (x, y)."""
        scale = tall / cap
        whole, at = pathops.Path(), 0
        for c in text:
            path, wide, room = outline(*glyphs[c], weight)
            at += min(room[0], 46) if at else 0
            moved = pathops.Path()
            path.draw(TransformPen(moved.getPen(), (1, 0, 0, 1, at, 0)))
            whole = both(whole, moved)
            at += wide + min(room[1], 46)
        left, _, right, _ = whole.bounds
        put = pathops.Path()
        whole.draw(TransformPen(put.getPen(), (scale, 0, 0, scale, x - (left + right) / 2 * scale, y - cap / 2 * scale)))
        return put

    def add(code, width, make):
        glyphs[chr(code)] = (lambda p, W, made=make: p.add(made()), width, SIDES)

    R = SIZE / 2
    full = lambda: disc(R, MID, R)

    # The face buttons by their shapes, then by their letters.
    def cross():
        a = R * 0.4
        return less(less(full(), bar(R - a, MID - a, R + a, MID + a, MARK)), bar(R - a, MID + a, R + a, MID - a, MARK))

    def circle():
        a = R * 0.52
        return less(full(), ring(disc(R, MID, a), MARK, R, MID, a))

    def square():
        a = R * 0.44
        mark = less(box(R - a, MID - a, R + a, MID + a, 30), box(R - a + MARK, MID - a + MARK, R + a - MARK, MID + a - MARK, 0))
        return less(full(), mark)

    def triangle():
        a = R * 0.56
        points = [(R, MID + a), (R - a * 0.9, MID - a * 0.56), (R + a * 0.9, MID - a * 0.56)]
        made = full()
        for i in range(3):
            made = less(made, bar(*points[i], *points[(i + 1) % 3], MARK * 0.94))
        return made

    for i, make in enumerate((cross, circle, square, triangle)):
        add(0xE000 + i, SIZE, make)
    for i, c in enumerate("ABXY"):
        add(0xE004 + i, SIZE, lambda c=c: less(full(), word(c, R, MID, SIZE * 0.56)))

    # The shoulders, lower and wider than the triggers under them.
    def shoulder(text):
        left = text.startswith("L")
        W = 960
        slab = box(0, MID - 290, W, MID + 290, 250 if left else 110, 110 if left else 250, 110, 110)
        return less(slab, word(text, W / 2, MID, 340))

    def trigger(text):
        left = "L" in text
        W = 860
        slab = box(0, LOW, W, HIGH, 380 if left else 170, 170 if left else 380, 110, 110)
        return less(slab, word(text, W / 2, MID - 60, 340))

    for i, text in enumerate(("L1", "R1", "L2", "R2", "LB", "RB", "LT", "RT", "L", "R", "ZL", "ZR")):
        pulls = text in ("L2", "R2", "LT", "RT", "ZL", "ZR")
        add(0xE008 + i, 860 if pulls else 960, lambda t=text, d=pulls: trigger(t) if d else shoulder(t))

    # The sticks: whole, pressed in, and pushed each way.
    def stick(text, tall):
        return both(ring(full(), 56, R, MID, R), less(disc(R, MID, R - 110), word(text, R, MID, tall)))

    def pushed(text, way):
        r = R - 150
        cap_ = less(disc(R, MID, r), word(text, R, MID, SIZE * 0.36))
        return both(cap_, arrow(R + way[0] * (R - 118), MID + way[1] * (R - 118), *way, 118))

    for i, text in enumerate("LR"):
        add(0xE014 + i, SIZE, lambda t=text: stick(t, SIZE * 0.42))
        for k, way in enumerate(WAYS):
            add(0xE01A + i * 4 + k, SIZE, lambda t=text, w=way: pushed(t, w))
    for i, text in enumerate(("L3", "R3", "LS", "RS")):
        add(0xE016 + i, SIZE, lambda t=text: stick(t, SIZE * 0.29))

    # The D-pad: whole, and with one arm lit.
    arm = 150

    def pad(inset=0.0):
        a, r = arm - inset, R - inset
        return both(box(R - r, MID - a, R + r, MID + a, 56), box(R - a, MID - r, R + a, MID + r, 56))

    def lit(way):
        a, far = arm, R
        spans = [sorted((0 if w == 0 else w * far, w * a)) if w else (-a, a) for w in way]
        one = box(R + spans[0][0], MID + spans[1][0], R + spans[0][1], MID + spans[1][1], 50)
        return both(less(pad(), pad(58)), one)

    add(0xE022, SIZE, pad)
    for k, way in enumerate(WAYS):
        add(0xE023 + k, SIZE, lambda w=way: lit(w))

    # What's in the middle of a gamepad.
    def lines(badge, half):
        for dy in (-150, 0, 150):
            badge = less(badge, bar(R - half, MID + dy, R + half, MID + dy, 72))
        return badge

    def rays():
        badge = box(R - 330, LOW, R + 330, HIGH, 190)
        for dx in (-1, 0, 1):
            badge = less(badge, bar(R + dx * 70, MID - 130, R + dx * 190, MID + (170 if dx else 210), 76))
        return badge

    def windows():
        def frame(x, y):
            a = 165
            return less(box(x - a, y - a, x + a, y + a, 24), box(x - a + 68, y - a + 68, x + a - 68, y + a - 68, 0))
        front = box(R - 62 - 165 - 40, MID - 62 - 165 - 40, R - 62 + 165 + 40, MID - 62 + 165 + 40, 24)
        return less(less(full(), less(frame(R + 85, MID + 85), front)), frame(R - 75, MID - 75))

    def home():
        roof = poly((R, MID + 290), (R - 300, MID + 10), (R + 300, MID + 10))
        walls = box(R - 205, MID - 230, R + 205, MID + 60, 20)
        return less(full(), less(both(roof, walls), box(R - 60, MID - 240, R + 60, MID - 40, 0)))

    def touchpad():
        slab = box(0, MID - 330, 1080, MID + 330, 130)
        slab = less(slab, box(70, MID - 260, 1010, MID + 260, 70))
        return both(slab, both(disc(540, MID + 40, 110), bar(400, MID - 165, 680, MID - 165, 60)))

    add(0xE027, SIZE, lambda: lines(box(R - 330, LOW, R + 330, HIGH, 190), 170))
    add(0xE028, SIZE, rays)
    add(0xE029, SIZE, lambda: lines(full(), 210))
    add(0xE02A, SIZE, windows)
    add(0xE02B, SIZE, lambda: less(less(full(), bar(R - 210, MID, R + 210, MID, 100)), bar(R, MID - 210, R, MID + 210, 100)))
    add(0xE02C, SIZE, lambda: less(full(), bar(R - 210, MID, R + 210, MID, 100)))
    add(0xE02D, SIZE, home)
    add(0xE02E, 1080, touchpad)

    # The mouse: each button, its wheel, and all of it moved.
    def mouse(x, half, chosen):
        r = half * 0.94
        body = box(x - half, LOW, x + half, HIGH, r)
        inner = box(x - half + 62, LOW + 62, x + half - 62, HIGH - 62, r - 62)
        split = MID + 60
        made = less(body, inner)
        made = both(made, pathops.op(body, box(x - half, split - 30, x + half, split + 30, 0), pathops.PathOp.INTERSECTION))
        made = both(made, box(x - 30, split, x + 30, HIGH - 30, 0))
        side = {"left": box(x - half, split, x, HIGH, 0), "right": box(x, split, x + half, HIGH, 0)}.get(chosen)
        if side is not None:
            made = both(made, pathops.op(body, side, pathops.PathOp.INTERSECTION))
        if chosen == "wheel":
            made = both(less(made, box(x - 130, split + 40, x + 130, HIGH - 62, 60)), box(x - 72, split + 70, x + 72, HIGH - 100, 72))
        return made

    for i, chosen in enumerate(("left", "right", "wheel")):
        add(0xE02F + i, 660, lambda c=chosen: mouse(330, 330, c))
    add(0xE032, 1080, lambda: both(both(mouse(540, 270, ""), arrow(120, MID, -1, 0, 120)), arrow(960, MID, 1, 0, 120)))

    # A key's two ends, and what's laid between them for a name.
    glyphs[chr(0xE033)] = (lambda p, W: p.add(box(0, LOW, 200, HIGH, 170, 0, 0, 170)), 200, (0, 0))
    glyphs[chr(0xE034)] = (lambda p, W: p.add(box(0, LOW, 200, HIGH, 0, 170, 170, 0)), 200, (0, 0))
    glyphs[chr(0xE035)] = (lambda p, W: p.add(box(0, LOW, 200, HIGH, 0)), 200, (0, 0))
