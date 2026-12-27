# The rowing boats moored along the valley's quay, each clinker built as
# they are: overlapping planks nailed over steamed ribs, on a keel, with a
# stem, a transom, thwarts on knees, bottom boards, rails, rowlocks and
# oars. Written as glb into the folder given last on Blender's command
# line, run with this script as its Python, the folder after the arguments'
# separator.
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import MeshBuilder

UP = Vector((0, 0, 1))
# Each boat moored along the quay: how far along the river, how far off the
# wall, how long, its colours, and whether it's under a cover.
MOORED = [
    (-76, 1.7, 4.6, 0, False), (-47, 1.8, 5.2, 1, False), (-38, 1.7, 4.2, 2, True), (-26, 1.9, 6.4, 3, False),
    (19, 1.8, 5.0, 4, False), (41, 2.0, 6.8, 5, False), (52, 1.7, 4.4, 1, True), (61, 1.8, 5.2, 0, False),
    (84, 1.8, 4.8, 2, False),
]
STRAKES = 8
STATIONS = 29
# How thick a plank is.
PLANK = 0.013
# How high the scum of the river stands on a hull over the waterline.
SCUM = 0.045
# Metres the peeling paint's photograph is across.
PAINT_SPAN = 0.8


def shades():
    """Each boat's colours: its hull, its top strake, its inside, and
    whether its rails and thwarts are varnished or painted."""
    return [
        ((0.022, 0.070, 0.110), (0.50, 0.47, 0.38), (0.25, 0.31, 0.29), True),
        ((0.50, 0.485, 0.42), (0.035, 0.10, 0.15), (0.22, 0.30, 0.32), True),
        ((0.030, 0.080, 0.050), (0.44, 0.40, 0.29), (0.32, 0.29, 0.20), True),
        ((0.19, 0.032, 0.022), (0.47, 0.44, 0.36), (0.36, 0.34, 0.27), False),
        ((0.020, 0.020, 0.021), (0.19, 0.032, 0.022), (0.17, 0.10, 0.055), True),
        ((0.085, 0.18, 0.185), (0.48, 0.46, 0.39), (0.34, 0.34, 0.28), False),
    ]


def painted(name, colour, worn, seed):
    """Paint of linear `colour` over wood, gone in flakes and along the
    grain where it's `worn`, more of it the higher."""
    img = bpy.data.images.load(common.scanned("wood_peeling_paint_weathered", "diff"), check_existing=True)
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    lum = rgb.mean(axis=2)
    # Bare wood is redder than the blue paint it was taken with.
    bare = np.clip((rgb[..., 0] - rgb[..., 2]) * 7.0 - 0.25, 0.0, 1.0)
    # Patches where it's kept: slow noise over the picture, tiling with it.
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w] / float(h) * math.tau
    kept = np.zeros((h, w), dtype=np.float32)
    for _ in range(9):
        a, b = rng.integers(-3, 4), rng.integers(-3, 4)
        kept += np.sin(a * x + b * y + rng.uniform(0, math.tau))
    kept = 1.0 / (1.0 + np.exp(-kept * 1.6))
    bare *= np.clip(worn * 2.0 - kept * (2.0 - worn * 2.0), 0.0, 1.0)
    srgb = np.array([common_srgb(c) for c in colour], dtype=np.float32)
    detail = np.clip(lum / max(float(np.median(lum[bare < 0.2])) if (bare < 0.2).any() else 0.3, 1e-3), 0.55, 1.35)
    paint = np.clip(srgb * (0.62 + 0.38 * detail[..., None]), 0.0, 1.0)
    px[..., :3] = paint * (1.0 - bare[..., None]) + rgb * 0.9 * bare[..., None]
    px[..., 3] = 1.0
    out = bpy.data.images.new(name, w, h, alpha=False)
    out.pixels.foreach_set(px.ravel())
    out.scale(512, 512)
    out.file_format = "JPEG"
    out.pack()
    return common.material(name, colour=out, normal=small(common.scanned("wood_peeling_paint_weathered", "nor_gl")), roughness=0.52)


def common_srgb(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def small(path, side=512):
    """The picture at `path`, not colour, `side` pixels a side."""
    img = common.load_image(path, colour=False)
    if img.size[0] > side:
        img.scale(side, side)
        img.pack()
    return img


def turned(img):
    """Picture `img` turned a quarter round, its grain then along x; one
    not colour is taken as a surface's normals, which turn with it."""
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = np.rot90(px.reshape(h, w, 4)).copy()
    if img.colorspace_settings.name == "Non-Color":
        px[..., 0], px[..., 1] = 1.0 - px[..., 1], px[..., 0].copy()
    img.pixels.foreach_set(px.ravel())
    img.pack()
    return img


def wood(name, scan, base, roughness, turn=False):
    maps = [common.load_image(common.scanned(scan, "diff")), common.load_image(common.scanned(scan, "nor_gl"), colour=False)]
    for img in maps:
        img.scale(512, 512)
        img.pack()
    if turn:
        maps = [turned(img) for img in maps]
    return common.material(name, colour=maps[0], normal=maps[1], base=base, roughness=roughness)


class Hull:
    """The lines of a boat `long` metres from its transom to its stem: x
    along it to the bow, z = 0 where it floats."""

    def __init__(self, long):
        self.long = long
        self.beam = 0.158 * long + 0.06
        self.sheer = 0.36 + 0.022 * long
        self.keel = -0.17 - 0.008 * long

    def at(self, f, t):
        """The outside of the planking `f` of the way to the bow and `t` of
        the way from the keel round to the rail."""
        # Widest a little aft of the middle, the transom three quarters of
        # that, the bow fine.
        if f < 0.44:
            wide = 0.72 + 0.28 * math.sin(f / 0.44 * math.pi / 2)
        else:
            g = (f - 0.44) / 0.56
            wide = (1.0 - g ** 2.35) ** 0.86
        top = self.sheer + 0.30 * max(0.0, f - 0.4) ** 1.7 * (self.long / 4.6) + 0.09 * max(0.0, 0.4 - f) ** 1.5
        low = self.keel + 0.10 * max(0.0, 0.22 - f) / 0.22 + 0.10 * max(0.0, f - 0.78) / 0.22
        # Round in the bilge amidships, sharpening forward to a vee.
        sharp = max(0.0, (f - 0.4) / 0.6) ** 1.4
        a = t * math.pi / 2
        round_y, round_z = math.sin(a) ** 0.86, 1.0 - math.cos(a) ** 0.92
        # Topsides flare a little past the round.
        y = wide * self.beam * ((1 - sharp) * (round_y * 0.93 + 0.07 * t) + sharp * t ** 1.12)
        z = low + (top - low) * ((1 - sharp) * (0.62 * round_z + 0.38 * t ** 1.5) + sharp * (0.25 * round_z + 0.75 * t))
        high = (z - low) / (top - low)
        # The stem rakes forward as it rises, the transom aft.
        x = -self.long / 2 + self.long * f
        x -= f ** 6 * self.long * 0.085 * (1.0 - high) ** 1.7
        x -= (1 - f) ** 8 * 0.11 * high
        return Vector((x, y, z))

    def out(self, f, t):
        """The way out of the planking there."""
        e = 0.004
        along = self.at(min(f + e, 1.0), t) - self.at(max(f - e, 0.0), t)
        round_ = self.at(f, min(t + e, 1.0)) - self.at(f, max(t - e, 0.0))
        n = along.cross(round_)
        if n.length < 1e-9:
            return Vector((0, 1, 0))
        n.normalize()
        # Straight down over the keel, never across the middle.
        return n if n.y >= 0 or t < 0.02 else -n

    def around(self, f, z):
        """How far round the planking stands `z` high, `f` along."""
        lo, hi = 0.0, 1.0
        for _ in range(24):
            mid = (lo + hi) / 2
            if self.at(f, mid).z < z:
                lo = mid
            else:
                hi = mid
        return lo

    def widths(self, count=8):
        """Half its width at the water at `count` even steps along it, from
        its transom to its stem."""
        fine = [self.at(k / 200, self.around(k / 200, 0.0)) for k in range(201)]
        a, c = fine[0].x, fine[-1].x
        out = []
        for k in range(count):
            x = a + (c - a) * k / (count - 1)
            p = min(fine, key=lambda q: abs(q.x - x))
            out.append(p.y)
        return a, c, out


def strip(b, rows, mat, uv, flip=False):
    """A sheet through `rows` of points, `uv` giving each its coordinates."""
    starts = [b.add([tuple(p) for p in row]) for row in rows]
    for k in range(len(rows) - 1):
        for i in range(len(rows[k]) - 1):
            idx = [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)]
            p = [rows[u][v] for u, v in idx]
            if (p[2] - p[0]).cross(p[3] - p[1]).length < 1e-9:
                continue
            if flip:
                idx = idx[::-1]
            b.face([starts[u] + v for u, v in idx], [uv(u, v) for u, v in idx], mat)


def bar(b, path, across, wide, deep, mat, scale=1.0 / 0.8, seed=0.0, close=True):
    """A timber along `path`, `wide` along `across` at each point and `deep`
    the other way, its edges eased."""
    n = len(path)
    ease = min(wide, deep) * 0.22
    shape = []
    for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        x, y = sx * wide / 2, sy * deep / 2
        one, two = (x, y - sy * ease), (x - sx * ease, y)
        shape += [one, two] if sx * sy > 0 else [two, one]
    rows, run = [], [0.0]
    for k, p in enumerate(path):
        p = Vector(p)
        along = (Vector(path[min(k + 1, n - 1)]) - Vector(path[max(k - 1, 0)])).normalized()
        side = Vector(across[k] if isinstance(across, list) else across)
        side = (side - along * side.dot(along)).normalized()
        up = along.cross(side).normalized()
        rows.append([p + side * x + up * y for x, y in shape + shape[:1]])
        if k:
            run.append(run[-1] + (p - Vector(path[k - 1])).length)
    girth = [0.0]
    for (x, y), (u, v) in zip(shape + shape[:1], (shape + shape[:1])[1:]):
        girth.append(girth[-1] + math.hypot(u - x, v - y))
    # Each side its own corners, so its edges are crisp.
    for i in range(8):
        strip(b, [[r[i], r[i + 1]] for r in rows], mat, lambda u, v, i=i: (run[u] * scale + seed, girth[i + v] * scale + seed * 1.7), flip=True)
    if close:
        for r, turn in ((rows[0], False), (rows[-1], True)):
            s = b.add([tuple(p) for p in r[:-1]])
            idx = list(range(s, s + 8))
            b.face(idx if turn else idx[::-1], [(x * scale, y * scale) for x, y in (shape if turn else shape[::-1])], mat)


def tube(b, path, radius, mat, sides=8, scale=1.0, taper=None):
    """A round length of something along `path`."""
    rows, run = [], 0.0
    n = len(path)
    for k, p in enumerate(path):
        p = Vector(p)
        along = (Vector(path[min(k + 1, n - 1)]) - Vector(path[max(k - 1, 0)])).normalized()
        side = along.cross(UP if abs(along.z) < 0.9 else Vector((1, 0, 0))).normalized()
        up = side.cross(along)
        r = radius * (taper(k / (n - 1)) if taper else 1.0)
        rows.append([p + side * math.cos(a) * r + up * math.sin(a) * r for a in [math.tau * i / sides for i in range(sides + 1)]])
    lengths = [0.0]
    for p, q in zip(path, path[1:]):
        lengths.append(lengths[-1] + (Vector(q) - Vector(p)).length)
    strip(b, rows, mat, lambda u, v: (lengths[u] * scale, v / sides * math.tau * radius * scale), flip=False)


def planking(b, h, rng, paint, top, inside, bottom, scum):
    """The planks, each lapped over the one below it, outside and in; its
    colour changing at the waterline and again over the scum."""
    for side in (1, -1):
        def m(p):
            return Vector((p.x, p.y * side, p.z))
        for k in range(STRAKES):
            # The garboard and the plank next to it are the widest.
            low, high = (k / STRAKES) ** 0.92, ((k + 1) / STRAKES) ** 0.92
            seed = rng.uniform(0, 9)
            fs = [i / (STATIONS - 1) for i in range(STATIONS)]
            fs = [f ** 0.92 for f in fs]
            foot, head, inner_foot, inner_head = [], [], [], []
            for f in fs:
                n0, n1 = h.out(f, low), h.out(f, high)
                fade = 1.0 - max(0.0, f - 0.93) / 0.07 * 0.85
                foot.append(h.at(f, low) + n0 * PLANK * fade)
                head.append(h.at(f, high))
                inner_foot.append(h.at(f, low) - n0 * 0.004)
                inner_head.append(h.at(f, high) - n1 * PLANK * fade)
            own = top if k == STRAKES - 1 else paint
            zones = [(-9.0, 0.0, bottom), (0.0, SCUM, scum), (SCUM, 9.0, own)]
            for z0, z1, mat in zones:
                rows, share = [], []
                for p, q in zip(foot, head):
                    s0 = max(0.0, min(1.0, (z0 - p.z) / max(q.z - p.z, 1e-6)))
                    s1 = max(0.0, min(1.0, (z1 - p.z) / max(q.z - p.z, 1e-6)))
                    mid = (s0 + s1) / 2
                    # Bowed a little across, as planks are.
                    rows.append([m(p.lerp(q, s)) for s in (s0, mid, s1)])
                    share.append((s0, mid, s1))
                size = [(q - p).length for p, q in zip(foot, head)]
                strip(b, rows, mat, lambda u, v: (rows[u][v].x / PAINT_SPAN + seed, seed * 2.3 + share[u][v] * size[u] / PAINT_SPAN), flip=side > 0)
            # The plank's lower edge, and its inside.
            strip(b, [[m(h.at(f, low) - h.out(f, low) * 0.002), m(p)] for f, p in zip(fs, foot)], bottom if k < 3 else own,
                  lambda u, v: (foot[u].x / PAINT_SPAN, v * 0.02), flip=side > 0)
            strip(b, [[m(p), m(q)] for p, q in zip(inner_foot, inner_head)], inside,
                  lambda u, v: (foot[u].x / PAINT_SPAN + seed, seed + v * 0.2), flip=side < 0)
            strip(b, [[m(q), m(h.at(f, high) - h.out(f, high) * 0.004)] for f, q in zip(fs, inner_head)], inside,
                  lambda u, v: (foot[u].x / PAINT_SPAN, v * 0.02), flip=side < 0)


def ribs(b, h, mat):
    """Steamed ribs bent in from rail to rail."""
    count = int(h.long / 0.27)
    for k in range(1, count):
        f = k / count
        if f > 0.93:
            continue
        ts = [i / 12 for i in range(13)]
        half = [h.at(f, t) - h.out(f, t) * (PLANK + 0.007) for t in ts]
        path = [Vector((half[0].x, -p.y, p.z)) for p in half[:0:-1]] + half
        path = [Vector((half[0].x, p.y, p.z)) for p in path]
        outward = [Vector((1, 0, 0))] * len(path)
        bar(b, path, outward, 0.026, 0.013, mat, close=False, seed=k * 0.37)


def rails(b, h, rail, inside):
    """The rubbing rail outside and the inwale inside, a cap over both,
    the breasthook in the bow and knees at the transom."""
    fs = [k / 40 for k in range(41)]
    for side in (1, -1):
        def m(p):
            return Vector((p.x, p.y * side, p.z))
        outer = [m(h.at(f, 1.0) + Vector((0, 0.016, -0.014))) for f in fs]
        inner = [m(h.at(f, 1.0) + Vector((0, -0.026 if h.at(f, 1.0).y > 0.05 else -0.004, -0.012))) for f in fs[:-1]]
        bar(b, outer, [UP] * len(outer), 0.036, 0.026, rail, seed=side * 0.3)
        bar(b, inner, [UP] * len(inner), 0.03, 0.02, rail, seed=side * 0.7)
        # A second, thinner rail under the first.
        low = [m(h.at(f, 0.885) + h.out(f, 0.885) * (PLANK * 0.7 + 0.006)) for f in fs]
        bar(b, low, [UP] * len(low), 0.02, 0.014, rail, seed=side * 1.3)
    # The breasthook.
    tip, back = h.at(1.0, 1.0), h.at(0.905, 1.0)
    rows = []
    for k in range(6):
        p = h.at(0.905 + 0.092 * k / 5, 1.0)
        in_ = 0.05 * (1 - k / 5)
        rows.append([Vector((p.x - in_ * 0.0, y * max(p.y - 0.01, 0.0), p.z + 0.012)) for y in (-1, -0.5, 0, 0.5, 1)])
    strip(b, rows, rail, lambda u, v: (u * 0.1, v * 0.06))
    p = h.at(0.0, 1.0)
    for side in (1, -1):
        s = b.add([(p.x + 0.02, side * (p.y - 0.02), p.z + 0.004), (p.x + 0.26, side * (h.at(0.055, 1.0).y - 0.02), p.z + 0.004),
                   (p.x + 0.09, side * (p.y - 0.10), p.z + 0.004), (p.x + 0.02, side * (p.y - 0.22), p.z + 0.004)])
        idx = [s, s + 1, s + 2, s + 3]
        b.face(idx if side < 0 else idx[::-1], [(0, 0), (0.3, 0), (0.1, 0.1), (0, 0.2)], rail)


def ends(b, h, rail, paint, bottom, name_mat):
    """The transom, the stem and the keel."""
    ts = [k / 16 for k in range(17)]
    edge = [h.at(0.0, t) for t in ts]
    for x_in, turn, mat in ((-0.012, True, name_mat), (0.022, False, name_mat)):
        rows = []
        for p in edge:
            q = p + Vector((x_in, 0, 0))
            rows.append([Vector((q.x, q.y * s, q.z)) for s in (-1, -0.5, 0, 0.5, 1)])
        # Its top rises to a low curve.
        top = rows[-1]
        rows.append([Vector((q.x - 0.006, q.y, q.z + 0.045 * math.cos(q.y / max(edge[-1].y, 0.1) * math.pi / 2) ** 0.7 + 0.004)) for q in top])
        strip(b, rows, mat, lambda u, v: (rows[u][v].y / 0.8, rows[u][v].z / 0.8), flip=not turn)
    p = edge[-1]
    crown = []
    for k in range(13):
        y = p.y * (k / 6 - 1)
        crown.append(Vector((p.x + 0.005, y, p.z + 0.045 * max(0.0, math.cos(y / p.y * math.pi / 2)) ** 0.7 + 0.008)))
    bar(b, crown, [Vector((1, 0, 0))] * 13, 0.046, 0.014, rail)
    # The keel, and the stem it turns up into.
    path = [h.at(f, 0.0) + Vector((0, 0, -0.03)) for f in [k / 24 for k in range(25)]]
    path = [Vector((q.x, 0, q.z)) for q in path]
    bar(b, path, [Vector((0, 1, 0))] * len(path), 0.04, 0.075, bottom)
    stem = [Vector((h.at(1.0, t).x + 0.022, 0, h.at(1.0, t).z)) for t in [k / 14 for k in range(15)]]
    last = stem[-1] - stem[-2]
    stem.append(stem[-1] + last.normalized() * 0.075)
    stem.insert(0, path[-1] - (path[-1] - path[-2]).normalized() * 0.03 + Vector((0, 0, 0.012)))
    split = next(i for i, q in enumerate(stem) if q.z > SCUM)
    bar(b, stem[:split + 1], [Vector((0, 1, 0))] * (split + 1), 0.044, 0.07, bottom)
    bar(b, stem[split:], [Vector((0, 1, 0))] * (len(stem) - split), 0.044, 0.07, rail)
    # A skeg aft under the keel.
    s = b.add([(-h.long * 0.49, 0.018, h.at(0.0, 0).z - 0.02), (-h.long * 0.2, 0.018, h.at(0.3, 0).z - 0.05), (-h.long * 0.485, 0.018, h.keel - 0.06),
               (-h.long * 0.49, -0.018, h.at(0.0, 0).z - 0.02), (-h.long * 0.2, -0.018, h.at(0.3, 0).z - 0.05), (-h.long * 0.485, -0.018, h.keel - 0.06)])
    b.face([s, s + 1, s + 2], [(0, 0), (1, 0), (0, 0.2)], bottom)
    b.face([s + 5, s + 4, s + 3], [(0, 0.2), (1, 0), (0, 0)], bottom)


def fittings(b, h, rng, thwart, boards, iron, rail, covered):
    """Bottom boards, thwarts and their knees, and rowlocks."""
    # Boards along the bottom, gaps between them.
    z = h.keel + 0.075
    for k in range(-3, 4):
        y = k * 0.118 + rng.uniform(-0.004, 0.004)
        lo, hi = 0.10, 0.84
        path = []
        for i in range(17):
            f = lo + (hi - lo) * i / 16
            t = h.around(f, z + abs(k) * 0.006)
            if h.at(f, t).y - 0.02 > abs(y) + 0.05:
                path.append(Vector((h.at(f, 0.3).x, y, max(z, h.at(f, 0.0).z + 0.035) + abs(k) * 0.006)))
        if len(path) > 2:
            bar(b, path, [Vector((0, 1, 0))] * len(path), 0.104, 0.016, boards, seed=k * 1.31)
    for f, wide in ((0.075, 0.34), (0.40, 0.21), (0.70, 0.20)):
        high = h.at(f, 1.0).z - 0.165
        y = h.at(f, h.around(f, high)).y - PLANK - 0.004
        x = h.at(f, 0.6).x
        if wide > 0.3:
            # The stern sheets, boards across from side to side.
            for j in range(3):
                g = f + (j - 1) * 0.118 / h.long
                x1 = h.at(g, 0.6).x + 0.03
                y1 = h.at(g, h.around(g, high)).y - PLANK - 0.004
                bar(b, [Vector((x1, -y1, high)), Vector((x1, 0, high)), Vector((x1, y1, high))], [Vector((1, 0, 0))] * 3, 0.112, 0.022, thwart, seed=j * 0.9)
        else:
            bar(b, [Vector((x, -y, high)), Vector((x, 0, high)), Vector((x, y, high))], [Vector((1, 0, 0))] * 3, wide, 0.026, thwart, seed=f * 7)
            # A pillar under its middle, and a knee at each end.
            bar(b, [Vector((x, 0, z)), Vector((x, 0, high - 0.013))], [Vector((1, 0, 0))] * 2, 0.045, 0.045, thwart)
            for side in (1, -1):
                for dx in (-wide * 0.28, wide * 0.28):
                    knee = []
                    for j in range(7):
                        a = j / 6 * math.pi / 2
                        knee.append(Vector((x + dx, side * (y - 0.012 - 0.12 * (1 - math.sin(a))), high + 0.016 + 0.125 * (1 - math.cos(a)))))
                    bar(b, knee, [Vector((1, 0, 0))] * 7, 0.022, 0.028, thwart)
        # The stringer the thwarts rest on.
    for side in (1, -1):
        path = []
        for i in range(25):
            f = 0.02 + 0.9 * i / 24
            t = h.around(f, h.at(f, 1.0).z - 0.19)
            q = h.at(f, t) - h.out(f, t) * (PLANK + 0.022)
            path.append(Vector((q.x, side * q.y, q.z)))
        bar(b, path, [UP] * len(path), 0.034, 0.018, thwart)
    # Rowlocks, galvanised, on blocks on the rail.
    for f in () if covered else (0.30, 0.60):
        p = h.at(f, 1.0)
        for side in (1, -1):
            c = Vector((p.x, side * (p.y - 0.006), p.z + 0.012))
            bar(b, [c + Vector((-0.09, 0, 0.004)), c + Vector((0.09, 0, 0.004))], [Vector((0, 1, 0))] * 2, 0.055, 0.022, rail)
            tube(b, [c + Vector((0, 0, 0.01)), c + Vector((0, 0, 0.05))], 0.008, iron)
            horn = [c + Vector((0.034 * math.cos(a) * (1.0 if abs(math.cos(a)) < 0.95 else 1.0), 0, 0.085 + 0.036 * math.sin(a))) for a in [math.pi * (0.88 + 1.24 * j / 12) for j in range(13)]]
            tube(b, horn, 0.0075, iron)


def oar(b, at, to, roll, shaft, blade, leather):
    """An oar from its grip at `at` to its blade's end at `to`."""
    at, to = Vector(at), Vector(to)
    along = (to - at).normalized()
    side = (Matrix.Rotation(roll, 3, along) @ along.cross(UP)).normalized()
    up = side.cross(along)
    long = (to - at).length
    n = 14

    def girth(t):
        return 0.72 if t < 0.06 else (1.0 if t < 0.5 else 1.0 - 0.4 * (t - 0.5) / 0.5)
    tube(b, [at + along * long * 0.98 * k / n for k in range(n + 1)], 0.0225, shaft, taper=girth, scale=1.2)
    tube(b, [at + along * long * (0.27 + 0.03 * k) for k in range(4)], 0.0265, leather)
    # The blade: narrow at its neck, widest near its end, dished a little.
    rows = []
    for k in range(9):
        t = k / 8
        half = 0.02 + 0.052 * math.sin(min(t * 1.25, 1.0) * math.pi / 2)
        if k == 8:
            half *= 0.82
        c = at + along * (long * (0.75 + 0.25 * t))
        rows.append([c + side * half * s + up * (0.010 * s * s) for s in (-1, -0.5, 0, 0.5, 1)])
    for lift, flip in ((0.006, False), (-0.006, True)):
        strip(b, [[p + up * lift for p in r] for r in rows], blade, lambda u, v: (u * 0.09, v * 0.035), flip=flip)
    for j in (0, 4):
        strip(b, [[r[j] - up * 0.006, r[j] + up * 0.006] for r in rows], blade, lambda u, v: (u * 0.09, v * 0.012), flip=j == 0)


def rope_coil(b, rng, at, radius, turns, mat):
    """Rope dropped in loose loops round `at`."""
    path = []
    steps = 18 * turns
    for k in range(steps + 1):
        a = math.tau * k / 18
        r = radius * (0.72 + 0.28 * math.sin(a * 0.31 + 1.0)) * rng.uniform(0.985, 1.015)
        path.append(Vector((at[0] + r * math.cos(a) + 0.03 * math.sin(a * 0.17), at[1] + r * math.sin(a), at[2] + 0.012 + 0.017 * k / 18 + 0.003 * math.sin(a * 3.1))))
    tube(b, path, 0.0095, mat, sides=6, scale=6.0)


def fender(b, h, f, side, mat):
    """A fender of old rope hung over the side."""
    p = h.at(f, 1.0)
    q = h.at(f, 0.72)
    top = Vector((p.x, side * (p.y + 0.035), p.z - 0.02))
    low = Vector((q.x, side * (max(q.y, p.y * 0.97) + 0.075), 0.12))
    tube(b, [Vector((p.x, side * (p.y - 0.045), p.z - 0.01)), Vector((p.x, side * p.y, p.z + 0.018)), top, top.lerp(low, 0.45)], 0.006, mat, sides=6)
    c = top.lerp(low, 0.4)
    tube(b, [c.lerp(low, k / 10) for k in range(11)], 0.058, mat, sides=12, scale=5.0,
         taper=lambda t: max(0.25, math.sin(min(max(t * 1.0, 0.0), 1.0) * math.pi) ** 0.35 * (0.94 + 0.06 * math.cos(t * 44))))


def cover(b, h, mat):
    """A canvas cover laced over the boat, sagging between the thwarts."""
    rows = []
    for k in range(33):
        f = 0.0 + 0.985 * k / 32
        p = h.at(f, 1.0)
        ridge = p.z + 0.17 * math.sin(min(f * 1.15, 1.0) * math.pi) ** 0.5 - 0.022 * abs(math.sin(f * math.pi * 3.0))
        row = []
        for j in range(-8, 9):
            s = j / 8
            y = (p.y + 0.028) * s
            z = p.z + 0.012 + (ridge - p.z) * (1 - abs(s)) ** 1.15 - 0.012 * math.sin(k * 1.9 + j * 0.8) * (1 - abs(s))
            row.append(Vector((p.x, y, z)))
        # Its hem hangs over the rail, scalloped between its lashings.
        hem = 0.085 + 0.022 * math.cos(f * h.long / 0.34 * math.tau)
        row = [Vector((p.x, row[0].y - 0.012, row[0].z - hem))] + row + [Vector((p.x, row[-1].y + 0.012, row[-1].z - hem))]
        rows.append(row)
    strip(b, rows, mat, lambda u, v: (rows[u][v].x * 1.6, rows[u][v].y * 1.6))
    strip(b, [[q - Vector((0, 0, 0.004)) for q in r] for r in rows], mat, lambda u, v: (rows[u][v].x * 1.6, rows[u][v].y * 1.6), flip=True)


def boat(name, long, k, covered, out_dir):
    common.reset()
    rng = random.Random(name)
    hull, top, inner, varnished = shades()[k % 6]
    seed = k + 1
    paint = painted("boat_hull", hull, 0.42, seed)
    strake = painted("boat_strake", top, 0.5, seed + 10)
    inside = painted("boat_inside", inner, 0.55, seed + 20)
    bottom = painted("boat_bottom", (0.055, 0.032, 0.022), 0.15, seed + 30)
    scum = painted("boat_scum", tuple(c * 0.3 + g * 0.7 for c, g in zip(hull, (0.030, 0.036, 0.016))), 0.3, seed + 40)
    rail = wood("boat_rail", "wood_table_worn", (0.92, 0.80, 0.66, 1), 0.42) if varnished else strake
    grey = wood("boat_boards", "rough_wood", (0.95, 0.88, 0.78, 1), 0.82, turn=True)
    iron = common.material("boat_iron", base=(0.33, 0.34, 0.34, 1), roughness=0.55, metallic=0.9)
    leather = common.material("boat_leather", base=(0.055, 0.026, 0.014, 1), roughness=0.6)
    hemp = common.surface_material("boat_rope", "ThatchedRoof001A", base=(0.80, 0.70, 0.52, 1), matte=True, roughness=0.95)
    h = Hull(long)
    b = MeshBuilder()
    planking(b, h, rng, paint, strake, inside, bottom, scum)
    ribs(b, h, grey if varnished else inside)
    rails(b, h, rail, inside)
    ends(b, h, rail, paint, bottom, rail if varnished else paint)
    fittings(b, h, rng, rail if varnished else grey, grey, iron, rail, covered)
    for side in () if covered else (1, -1):
        rest = h.at(0.55, 1.0).z - 0.165 + 0.04
        oar(b, (long * 0.27, side * h.beam * 0.30, rest + 0.05), (-long * 0.27 - 0.3, side * h.beam * 0.42, rest + 0.0), 0.2 * side,
            rail, strake if k % 2 else rail, leather)
    rope_coil(b, rng, (h.at(0.6, 0.3).x, 0.03, h.keel + 0.09), 0.14, 5, hemp)
    for g in (0.27, 0.66):
        fender(b, h, g, 1 if k % 2 else -1, hemp)
        fender(b, h, g, -1 if k % 2 else 1, hemp)
    if covered:
        cover(b, h, common.surface_material("boat_canvas", "Concrete034", base=(0.20, 0.25, 0.22, 1), matte=True, roughness=0.95))
    ob = b.build(name)
    common.export(os.path.join(out_dir, name + ".glb"), [], [ob])
    a, c, widths = h.widths()
    print("BOAT", name, len(b.faces), "faces, at the water from %.3f to %.3f," % (a, c), "half as wide as", " ".join("%.3f" % w for w in widths))


if __name__ == "__main__":
    out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    for i, (_, _, long, k, covered) in enumerate(MOORED):
        boat("boat_%d" % i, long, k, covered, out)
